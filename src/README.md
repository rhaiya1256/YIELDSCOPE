# Source layout index

YIELDSCOPE is a polyglot project with two independently buildable services. To preserve each ecosystem's conventional layout, implementation code is kept in these modules rather than duplicated here:

- Java/Spring Boot API: [`../backend/src/main/java`](../backend/src/main/java)
- Java tests: [`../backend/src/test/java`](../backend/src/test/java)
- Python/FastAPI inference service: [`../python_service`](../python_service)
- Dataset preparation and ML experiments: [`../scripts`](../scripts)
- Python tests: [`../tests`](../tests)

The separation keeps the Java API and Python model service independently testable and deployable.
