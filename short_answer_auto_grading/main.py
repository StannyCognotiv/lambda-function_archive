import nltk
from nltk.tokenize import sent_tokenize
import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import logging 
import ast 
import os 
import json

# nltk.download('punkt') # pre-downloaded through Docker image
# nltk.download('punkt_tab') # pre-downloaded through Docker image

class SemanticAnswerGrader:
    """
    A class for semantically grading student answers against reference answers using sentence embeddings.

    This grader uses NLP model to generate dense vector representations of text
    and computes similarity scores between student and reference answers at the sentence level.

    Attributes:
        model: SentenceTransformer model used for generating text embeddings

    Args:
        model_name (str): Name of the pre-trained sentence transformer model to use.
            Defaults to 'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2' used to be 'sentence-transformers/distiluse-base-multilingual-cased-v2'.
    """

    def __init__(self, model_name='sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2'):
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
        total_score = self.calculate_split_score(similarity_matrix) # score is calculated based on the mean of score for EACH sentence in the REFERENCE ANSWER, not affected by the number of lines in the student's answer.
        return total_score

if __name__ == '__main__':
    
    # Setup Log
    default_log_args = {
    "level": logging.DEBUG if os.environ.get("DEBUG", False) else logging.INFO,
    "format": "%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    "datefmt": "%d-%b-%y %H:%M",
    "force": True,
    }
    logging.basicConfig(**default_log_args)
    logger = logging.getLogger()
    
    def lambda_handler(event, context):
        logger.info(f'Lambda function ARN: {context.invoked_function_arn}')
        logger.info(f'Received event: {json.dumps(event)}')

        # get request
        json_body = json.loads(event['body'])
        reference_answer = json_body.get("reference_answer")
        student_answer = json_body.get("student_answer")

        try:
            grader = SemanticAnswerGrader()
            score = grader.grade_answer(reference_answer, student_answer)

            logger.info(f'Score: {float(score)}')

            return {
                'statusCode': 200,
                'body': json.dumps({
                    'score': float(score)
                })
            }
        
        except Exception:
            logger.exception("MAIN FUNCTION FAILED!")