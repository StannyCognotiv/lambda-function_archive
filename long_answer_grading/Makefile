.PHONY: help
help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-30s\033[0m %s\n", $$1, $$2}'

.PHONY: build
build: ## Build docker image
	@docker build --platform linux/amd64 -t long_answer_grading .

.PHONY: run
run: ## Run in docker container
	@docker rm long_answer_grading || true
	@docker run -p 9000:8080 --name long_answer_grading long_answer_grading 

test: ## Test invocation 
	@curl -XPOST "http://localhost:9000/2015-03-31/functions/function/invocations" -d '{"body": "{\"question\": \"Explain the concept of photosynthesis in plants, including the reactants, products, and the overall process.\", \"reference_answer\": \"Photosynthesis is the process by which plants convert light energy into chemical energy in the form of sugars.  It uses carbon dioxide and water as reactants, and produces glucose (a type of sugar) and oxygen as products.  The process involves capturing light energy with chlorophyll, a pigment found in chloroplasts, and using that energy to convert carbon dioxide and water into glucose. Oxygen is released as a byproduct.\", \"student_answer\": \"Plants use sunlight to make food.  They take in water and carbon dioxide, and then make sugar and oxygen.  It happens in the leaves.\"}"}'
	@curl -XPOST "http://localhost:9000/2015-03-31/functions/function/invocations" -d '{"body": "{\"question\": \"Describe the main differences between mitosis and meiosis.\", \"reference_answer\": \"Mitosis is a type of cell division that results in two identical daughter cells, each with the same number of chromosomes as the parent cell. It is used for growth and repair. Meiosis, on the other hand, is a type of cell division that results in four genetically different daughter cells, each with half the number of chromosomes as the parent cell.  It is used for sexual reproduction.\", \"student_answer\": \"Mitosis makes two cells, meiosis makes four.  Mitosis is for growing, meiosis is for babies.\"}"}'
	@curl -XPOST "http://localhost:9000/2015-03-31/functions/function/invocations" -d '{"body": "{\"question\": \"Discuss the impact of the Industrial Revolution on society, including both positive and negative effects.\", \"reference_answer\": \"The Industrial Revolution brought about significant societal changes.  Positive impacts included increased production of goods, technological advancements, and the growth of cities.  Negative impacts included pollution, poor working conditions, and social inequality.  The shift from agrarian societies to industrial ones fundamentally altered the way people lived and worked.\", \"student_answer\": \"The Industrial Revolution made lots of new things, but also made pollution and bad jobs.\"}"}'

