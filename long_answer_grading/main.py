# -*- coding: utf-8 -*-
"""Long Answer Auto-Grading

# Extract Answer Key Pointers
"""

import pandas as pd
import openai
import json
import os

from datetime import datetime

def generate_answer_pointers_extraction_message(question_text, reference_answer_text):
    """
    Generates a message for extracting essential points from a reference answer to create a condensed answer pointers for evaluating student responses.

    Args:
        question_text (str): The text of the question.
        reference_answer_text (str): The corresponding reference answer text.

    Returns:
        string: A formatted message to be used to send to LLM to extract essential points from the reference answer.
    """

    text_message = f"""# Instruction
Act as an experienced teacher. I will provide a question and its corresponding reference answer. \
Your task is to extract the essential points from the reference answer to create a concise guide. \
These points should represent the critical ideas necessary for evaluating student responses. \
Each extracted point must convey only one essential idea and be structured as a complete sentence.

Format your output as a JSON list of full sentences enclosed in square brackets. \
For example: ["Key idea 1", "Key idea 2", "Key idea 3"].

Question: {question_text}

Reference Answer: {reference_answer_text}
"""

    full_message = [
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": text_message,
                    },
                ],
            },
        ]

    return full_message

def ask_openai(full_message, model="gpt-4o-2024-08-06"):
    """
    Asks the OpenAI chat model a question

    Parameters
    ----------
    full_message : list
        A list of messages to send to the AI model. The last message in the list
        should be the question.

    model : str, optional
        The name of the OpenAI model to use. Defaults to "gpt-4o-2024-08-06".

    Returns
    -------
    response : openai.ChatCompletionResponse
        The response from the AI model.
    """

    # Initialize the client
    client = openai.OpenAI()

    # Call AI Model
    response = client.chat.completions.create(
        model=model,
        messages=full_message,
        temperature=0
        )

    # Extract response message and token usage
    response_message = response.choices[0].message.content
    token_usage_dict = {}
    token_usage_dict['prompt_tokens'] = response.usage.prompt_tokens
    token_usage_dict['completion_tokens'] = response.usage.completion_tokens
    token_usage_dict['total_tokens'] = response.usage.total_tokens

    return response_message, token_usage_dict


def answer_pointers_extraction(question_text, reference_answer_text):
    """
    Function to extract essential points from a reference answer to create a set of condensed answer pointers for evaluating student responses.

    Args:
        question_text (str): The text of the question.
        reference_answer_text (str): The corresponding reference answer text.

    Returns:
        tuple: A tuple containing the response message from the Open AI LLM and the token usage information.
    """

    # Prepare message to send to Open AI LLM
    full_message = generate_answer_pointers_extraction_message(question_text, reference_answer_text)

    # Process information using Open AI LLM
    response_message, token_usage = ask_openai(full_message)

    return response_message, token_usage



"""# Grader"""

# import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

import nltk
from nltk.tokenize import sent_tokenize
# nltk.download('punkt', download_dir='./nltk_data') # downloaded through cli
# nltk.download('punkt_tab', download_dir='./nltk_data') # downloaded through cli

class SemanticAnswerGrader:
    """
    A class for semantically grading student answers against reference answers using sentence embeddings.

    This grader uses NLP model to generate dense vector representations of text
    and computes similarity scores between student and reference answers at the sentence level.

    Attributes:
        model: SentenceTransformer model used for generating text embeddings

    Args:
        model_name (str): Name of the pre-trained sentence transformer model to use.
            Defaults to 'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2'.
    """

    def __init__(self, model_name='model/paraphrase-multilingual-MiniLM-L12-v2'):
        self.model = SentenceTransformer(model_name)

    def preprocess_text(self, text):
        """
        Performs basic text preprocessing operations.

        Args:
            text (str): Input text to preprocess

        Returns:
            str: Preprocessed text in lowercase with whitespace stripped
        """
        return text.lower().strip()

    def generate_embedding(self, text):
        """
        Generates dense vector representations for input text using the sentence transformer model.

        Args:
            text (str or List[str]): Input text or list of texts to encode

        Returns:
            numpy.ndarray: Vector embedding(s) of the input text(s)
        """
        return self.model.encode(text)

    def calculate_split_score(self, similarity_matrix):
        """
        Calculates the overall similarity score from a matrix of sentence-level similarities.

        For each reference sentence, finds the most similar student sentence and averages
        these maximum similarities to produce a final score.

        Args:
            similarity_matrix (numpy.ndarray): Matrix of cosine similarities between reference
                and student sentences, shape (num_ref_sentences, num_student_sentences)

        Returns:
            float: Final similarity score between 0 and 1
        """
        max_score_per_sentence = np.max(similarity_matrix, axis=1)
        return np.mean(max_score_per_sentence)

    def grade_answer(self, ref_answer, student_answer):
        """
        Grades a student answer by comparing it semantically to a reference answer.

        The grading process:
        1. Preprocesses both answers
        2. Splits them into sentences
        3. Generates embeddings for all sentences
        4. Computes cosine similarities between all pairs of reference and student sentences
        5. Calculates final score based on best matches for each reference sentence

        Args:
            ref_answer (str): Reference answer text
            student_answer (str): Student answer text to grade

        Returns:
            float: Similarity score between 0 and 1, where 1 indicates perfect semantic similarity
                  and 0 indicates no similarity
        """
        # Preprocess text
        preprocessed_ref = self.preprocess_text(ref_answer)
        preprocessed_student = self.preprocess_text(student_answer)

        # Split into sentences
        ref_sentences = sent_tokenize(preprocessed_ref)
        student_sentences = sent_tokenize(preprocessed_student)

        # Get embeddings for all sentences
        ref_embedding = self.generate_embedding(ref_sentences)
        student_embedding = self.generate_embedding(student_sentences)

        # Compute similarity matrix
        similarity_matrix = cosine_similarity(ref_embedding, student_embedding)

        # Compute total score for split sentence
        total_score = self.calculate_split_score(similarity_matrix)
        return total_score

    def grade_answer_long(self, ref_answer_list, student_answer):
        """
        Grades a student answer by comparing it semantically to a list of answer key pointers.
        For long answer questions

        The grading process:
        1. Preprocesses both answers
        2. Splits them into sentences
        3. Generates embeddings for all sentences
        4. Computes cosine similarities between all pairs of reference and student sentences
        5. Calculates final score based on best matches for each reference sentence

        Args:
            ref_answer_list (str): List of extracted pointers from reference answer
            student_answer (str): Student answer text to grade

        Returns:
            float: Similarity score between 0 and 1, where 1 indicates perfect semantic similarity
                  and 0 indicates no similarity
        """
        # Preprocess text
        preprocessed_ref = [self.preprocess_text(text) for text in ref_answer_list]
        preprocessed_student = self.preprocess_text(student_answer)

        # Split into sentences
        ref_sentences = preprocessed_ref
        student_sentences = sent_tokenize(preprocessed_student)

        # Get embeddings for all sentences
        ref_embedding = self.generate_embedding(ref_sentences)
        student_embedding = self.generate_embedding(student_sentences)

        # Compute similarity matrix
        similarity_matrix = cosine_similarity(ref_embedding, student_embedding)

        # Compute total score for split sentence
        total_score = self.calculate_split_score(similarity_matrix)
        return total_score




"""# Example Code"""

question = "Evaluate the effectiveness of different strategies used to manage coastal erosion, considering their environmental impact, cost, and long-term sustainability. Support your answer with specific examples."

reference_answer = """Coastal erosion management strategies can be broadly categorized into hard and soft engineering approaches, each with their own advantages and limitations. Hard engineering solutions include sea walls, groynes, and rock armor (rip-rap), while soft engineering involves beach nourishment, dune regeneration, and managed retreat.
Sea walls provide robust protection against wave action and can effectively protect valuable coastal infrastructure. For example, the sea wall at Blackpool, UK, has successfully protected the tourist seafront for decades. However, they are extremely expensive to construct and maintain, often costing millions of dollars per kilometer. They can also cause environmental problems by preventing natural coastal processes and potentially increasing erosion at their edges. Additionally, they can be visually intrusive and negatively impact tourism.
Groynes work by trapping sediment and building up beaches, as demonstrated successfully along many British coastlines. While cheaper than sea walls, they can disrupt longshore drift, causing sediment starvation and increased erosion downdrift. This creates a knock-on effect where more groynes are needed along the coast, increasing both financial and environmental costs.
Soft engineering approaches tend to be more environmentally friendly and sustainable. Beach nourishment, as used in Miami Beach, Florida, works with natural processes by adding sand to eroding beaches. While this needs regular replenishment, it maintains natural beach aesthetics and provides recreational benefits. However, the sourcing of appropriate sediment can be problematic and expensive, and the process may need to be repeated regularly.
Managed retreat represents a long-term sustainable approach, acknowledging that some coastal erosion is inevitable. This strategy, as implemented in parts of the UK's East Anglian coast, involves deliberately allowing certain areas to flood or erode while focusing protection on high-value areas. While this is environmentally sound and cost-effective in the long term, it faces significant social and political challenges, particularly regarding the relocation of coastal communities.
The most effective approach often involves combining multiple strategies based on specific local conditions, considering factors such as wave energy, sediment type, and economic value of protected areas. A comprehensive coastal management plan should also consider future climate change impacts, including sea-level rise and increased storm frequency.
"""

student_answers = [
    """Coastal erosion can be managed through hard and soft engineering strategies, each with different benefits and drawbacks. Hard engineering includes sea walls and groynes, while soft engineering involves beach nourishment and managed retreat.
Sea walls are very effective at protecting the coast from waves and erosion, as seen in places like Blackpool. However, they are very expensive to build and maintain, and can cause environmental problems by disrupting natural coastal processes. They can also be unattractive and affect tourism.
Groynes help build up beaches by trapping sand, but they can cause problems further along the coast by interrupting the movement of sand. This means more groynes need to be built, which increases costs and environmental impact.
Soft engineering approaches are generally better for the environment. Beach nourishment involves adding sand to beaches, which maintains their natural appearance and helps tourism. However, this needs to be done regularly and finding suitable sand can be expensive.
Managed retreat is a long-term solution that allows some areas to erode naturally while protecting more valuable areas. While this is environmentally friendly and cost-effective, it's often unpopular with local communities who need to relocate.
The best approach is usually to use a combination of these strategies based on local conditions and needs, while also considering future climate change impacts.
    """,
    """Coastal erosion can be managed using different methods. Sea walls are built to stop waves from eroding the coast, but they are very expensive and can look ugly. Groynes are wooden barriers that trap sand on beaches, but they can cause problems in other areas.
Beach nourishment means adding more sand to beaches that are being eroded. This helps protect the coast but needs to be done many times. Sometimes authorities let some areas erode naturally to save money.
These different methods all have good and bad points, and what works best depends on the specific location.
    """
]

"""## Extract Answer Key Pointers"""

# response_message, token_usage = answer_pointers_extraction(question, reference_answer)
# reference_answer_list = json.loads(response_message.replace('```json\n', '').replace('\n```', ''))

"""## Grade Answer"""

# Example Usage
# grader = SemanticAnswerGrader()

# result = grader.grade_answer_long(reference_answer_list, student_answers[0])
# print("First answer score:", result)

# result = grader.grade_answer_long(reference_answer_list, student_answers[1])
# print("Second answer score:", result)

grader = SemanticAnswerGrader()


import logging
import boto3
import ast

# Setup Log
default_log_args = {
    "level": logging.DEBUG if os.environ.get("DEBUG", False) else logging.INFO,
    "format": "%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    "datefmt": "%d-%b-%y %H:%M",
    "force": True,
}
logging.basicConfig(**default_log_args)
logger = logging.getLogger()

# Get OpenAI Key
ssm_client = boto3.client('ssm')
ssm_parameter = ssm_client.get_parameter(Name='OPENAI_CREDENTIALS', WithDecryption=True)
os.environ['OPENAI_API_KEY'] = ast.literal_eval(ssm_parameter['Parameter']['Value'])['OPENAI_API_KEY']


def lambda_handler(event, context):
    logger.info(f'Lambda function ARN: {context.invoked_function_arn}')
    logger.info(f'Received event: {json.dumps(event)}')

    # get request
    json_body = json.loads(event['body'])
    question = json_body.get("question")
    reference_answer = json_body.get("reference_answer")
    student_answer = json_body.get("student_answer")

    try:
        response_message, token_usage = answer_pointers_extraction(question, reference_answer)
        reference_answer_list = json.loads(response_message.replace('```json\n', '').replace('\n```', ''))

        # grader = SemanticAnswerGrader()
        score = grader.grade_answer_long(reference_answer_list, student_answer)

        logger.info(f'Score: {float(score)}')
        logger.info(f'Token usage: {token_usage}')

        return {
            'statusCode': 200,
            'body': json.dumps({
                'score': float(score)
            })
        }
    
    except Exception:
        logger.exception("MAIN FUNCTION FAILED!")
