package com.yieldscope.api;

import com.yieldscope.service.MlServiceUnavailableException;
import com.yieldscope.service.ValuationNotFoundException;
import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

@RestControllerAdvice
public class ApiExceptionHandler {
    @ExceptionHandler(MethodArgumentNotValidException.class)
    ProblemDetail handleValidation(MethodArgumentNotValidException ex) {
        ProblemDetail detail = ProblemDetail.forStatus(HttpStatus.BAD_REQUEST);
        detail.setTitle("Invalid valuation request");
        detail.setDetail("Check required fields and numeric constraints.");
        return detail;
    }

    @ExceptionHandler(IllegalArgumentException.class)
    ProblemDetail handleBadInput(IllegalArgumentException ex) {
        ProblemDetail detail = ProblemDetail.forStatus(HttpStatus.BAD_REQUEST);
        detail.setTitle("Invalid input");
        detail.setDetail(ex.getMessage());
        return detail;
    }

    @ExceptionHandler(ValuationNotFoundException.class)
    ProblemDetail handleNotFound(ValuationNotFoundException ex) {
        ProblemDetail detail = ProblemDetail.forStatus(HttpStatus.NOT_FOUND);
        detail.setTitle("Valuation not found");
        detail.setDetail(ex.getMessage());
        return detail;
    }

    @ExceptionHandler(MlServiceUnavailableException.class)
    ProblemDetail handleMlUnavailable(MlServiceUnavailableException ex) {
        ProblemDetail detail = ProblemDetail.forStatus(HttpStatus.SERVICE_UNAVAILABLE);
        detail.setTitle("ML inference unavailable");
        detail.setDetail(ex.getMessage());
        return detail;
    }
}
