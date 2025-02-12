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

.PHONY: test-1
test-1: ## Invoke Test 1 (~0.79)
	@curl -XPOST "http://localhost:9000/2015-03-31/functions/function/invocations" -d '{"body": "{\"question\": \"Explain the concept of photosynthesis in plants, including the reactants, products, and the overall process.\", \"reference_answer\": \"Photosynthesis is the process by which plants convert light energy into chemical energy in the form of sugars.  It uses carbon dioxide and water as reactants, and produces glucose (a type of sugar) and oxygen as products.  The process involves capturing light energy with chlorophyll, a pigment found in chloroplasts, and using that energy to convert carbon dioxide and water into glucose. Oxygen is released as a byproduct.\", \"student_answer\": \"Plants use sunlight to make food.  They take in water and carbon dioxide, and then make sugar and oxygen.  It happens in the leaves.\"}"}'

.PHONY: test-2
test-2: ## Invoke Test 2 (~0.)
	@curl -XPOST "http://localhost:9000/2015-03-31/functions/function/invocations" -d '{"body": "{\"question\": \"Discuss the impact of the Industrial Revolution on society, including both positive and negative effects.\", \"reference_answer\": \"The Industrial Revolution brought about significant societal changes.  Positive impacts included increased production of goods, technological advancements, and the growth of cities.  Negative impacts included pollution, poor working conditions, and social inequality.  The shift from agrarian societies to industrial ones fundamentally altered the way people lived and worked.\", \"student_answer\": \"The Industrial Revolution made lots of new things, but also made pollution and bad jobs.\"}"}'

.PHONY: test-3
test-3: ## Invoke Test 3 (~0.63)
	@curl -XPOST "http://localhost:9000/2015-03-31/functions/function/invocations" -d '{"body": "{\"question\": \"Discuss the impact of the Industrial Revolution on society, including both positive and negative effects.\", \"reference_answer\": \"The Industrial Revolution brought about significant societal changes.  Positive impacts included increased production of goods, technological advancements, and the growth of cities.  Negative impacts included pollution, poor working conditions, and social inequality.  The shift from agrarian societies to industrial ones fundamentally altered the way people lived and worked.\", \"student_answer\": \"The Industrial Revolution made lots of new things, but also made pollution and bad jobs.\"}"}'

.PHONY: test-4
test-4: ## Invoke Test 4 (~0.79)
	@curl -XPOST "http://localhost:9000/2015-03-31/functions/function/invocations" -d '{"body": "{\"question\": \"Explain the concept of photosynthesis in plants, including the reactants, products, and the overall process.\", \"reference_answer\": \"Photosynthesis is the process by which plants convert light energy into chemical energy in the form of sugars. It uses carbon dioxide and water as reactants, and produces glucose (a type of sugar) and oxygen as products. The process involves capturing light energy with chlorophyll, a pigment found in chloroplasts, and using that energy to convert carbon dioxide and water into glucose. Oxygen is released as a byproduct.\", \"student_answer\": \"Photosynthesis is a crucial biological process performed by plants, algae, and some bacteria.  It's how they convert light energy into chemical energy, specifically in the form of glucose, which is a type of sugar the plant uses for food.  The process takes place in organelles called chloroplasts, which contain the green pigment chlorophyll. Chlorophyll captures light energy from the sun.  The plant takes in carbon dioxide from the atmosphere and water from the soil through its roots.  Inside the chloroplasts, the light energy is used to convert carbon dioxide and water into glucose and oxygen.  The oxygen is released into the atmosphere as a byproduct, while the glucose is used by the plant for energy and growth.\"}"}'
