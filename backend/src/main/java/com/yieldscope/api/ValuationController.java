package com.yieldscope.api;

import com.yieldscope.service.ValuationService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/valuations")
public class ValuationController {
    private final ValuationService valuationService;

    public ValuationController(ValuationService valuationService) {
        this.valuationService = valuationService;
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public ValuationResponse estimate(@RequestBody @Valid ValuationRequest request) {
        if (!request.isin().matches("[A-Z]{2}[A-Z0-9]{10}")) {
            throw new IllegalArgumentException("ISIN must contain 12 uppercase alphanumeric characters");
        }
        return valuationService.estimate(request.isin(), request);
    }

    @GetMapping("/{id}")
    public ValuationResponse getById(@PathVariable Long id) {
        return valuationService.getById(id);
    }
}
