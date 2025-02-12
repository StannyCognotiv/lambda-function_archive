FROM public.ecr.aws/lambda/provided:al2023-x86_64 AS model

# Install the specified system packages 
RUN dnf install -y git-lfs awscli
RUN git lfs install
RUN git clone --depth 1 https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 /tmp/model/paraphrase-multilingual-MiniLM-L12-v2
RUN rm -rf /tmp/model/paraphrase-multilingual-MiniLM-L12-v2/.git
RUN rm -rf /tmp/model/.git
RUN cd /tmp && mkdir files



# Second build stage transfers only model files from previous stage
FROM public.ecr.aws/lambda/python:3.10

# Copy model directory into /var/task
COPY --from=model /tmp/model ${LAMBDA_TASK_ROOT}/model
COPY --from=model /tmp/files ${LAMBDA_TASK_ROOT}
RUN pip install --upgrade pip
COPY requirements.txt ${LAMBDA_TASK_ROOT}
RUN pip install -r requirements.txt --no-cache-dir

# Prepare nltk data
RUN python -m nltk.downloader -d ${LAMBDA_TASK_ROOT}/nltk_data punkt
RUN python -m nltk.downloader -d ${LAMBDA_TASK_ROOT}/nltk_data punkt_tab
ENV NLTK_DATA=${LAMBDA_TASK_ROOT}/nltk_data

# Copy function code into /var/task
COPY main.py ${LAMBDA_TASK_ROOT}

# Set the CMD to your handler (could also be done as a parameter override outside of the Dockerfile)
CMD [ "main.lambda_handler" ]
