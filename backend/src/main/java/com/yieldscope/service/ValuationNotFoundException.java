package com.yieldscope.service;

public class ValuationNotFoundException extends RuntimeException {
    public ValuationNotFoundException(Long id) {
        super("Valuation record not found: " + id);
    }
}
