# Short Answer Auto Grading

## Google Colab
The original code is from this Google Colab created by Yuanfeng:
https://colab.research.google.com/drive/176kiwOuZqtgl5hR2fw0Y9E_YtHkNfOZu?usp=sharing#scrollTo=Qxx9YCGnzyBM


## Hosted on

### Lambda Function
https://243373206522-manzwdvv.ap-southeast-1.console.aws.amazon.com/lambda/home?region=ap-southeast-1#/functions/short_answer_auto_grading

### ECR Image
https://ap-southeast-1.console.aws.amazon.com/ecr/repositories/private/243373206522/short_answer_auto_grading?region=ap-southeast-1


## Request & Response

### Endpoint
`POST` `https://ry5r454ifvuin7riajwbjoijyi0itlnp.lambda-url.ap-southeast-1.on.aws`

### Request
```json
{
    "reference_answer": "Photosynthesis is the process by which plants convert light energy into chemical energy.",
    "student_answer": "Photosynthesis is the process by plants to convert light energy into chemical energy."
}
```

### Response
```json
{
    "score": 0.9983984231948853
}
```
