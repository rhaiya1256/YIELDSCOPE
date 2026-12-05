# Root Dockerfile: builds the Java/Spring Boot API.
FROM maven:3.9.11-eclipse-temurin-21 AS build
WORKDIR /workspace
COPY backend/pom.xml backend/pom.xml
COPY backend/src backend/src
RUN mvn -f backend/pom.xml --no-transfer-progress clean package -DskipTests

FROM eclipse-temurin:21.0.8_9-jre
WORKDIR /app
COPY --from=build /workspace/backend/target/yieldscope-api-0.1.0-SNAPSHOT.jar /app/app.jar
EXPOSE 8080
ENTRYPOINT ["java", "-XX:+UseContainerSupport", "-jar", "/app/app.jar"]
