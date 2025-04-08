.PHONY: help
help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-30s\033[0m %s\n", $$1, $$2}'

.PHONY: build
build: ## Build docker image
	@docker build --platform linux/amd64 -t short_answer_auto_grading .

.PHONY: run
run: ## Run in docker container
	@docker rm short_answer_auto_grading || true
	@docker run -p 9001:8080 --name short_answer_auto_grading short_answer_auto_grading 

.PHONY: test-1
test-1: ## Invoke Test 1
	@curl -XPOST "http://localhost:9001/2015-03-31/functions/function/invocations" -d '{"body": "{ \"reference_answer\": \"Photosynthesis is the process by which plants convert light energy into chemical energy.\", \"student_answer\": \"Photosynthesis is the process by plants to convert light energy into chemical energy.\" }"}'
