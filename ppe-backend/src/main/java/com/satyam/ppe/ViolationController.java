package com.satyam.ppe;

import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/violations")
@CrossOrigin(origins = "*")
public class ViolationController {

    private final ViolationRepository repository;

    public ViolationController(ViolationRepository repository) {
        this.repository = repository;
    }

    @GetMapping
    public List<Violation> getAllViolations() {
        return repository.findAll();
    }

    @PostMapping
    public Violation createViolation(@RequestBody Violation violation) {
        if (violation.getStatus() == null || violation.getStatus().isBlank()) {
            violation.setStatus("OPEN");
        }
        return repository.save(violation);
    }

    @PutMapping("/{id}/resolve")
    public Violation resolveViolation(@PathVariable Long id) {
        Violation violation = repository.findById(id)
                .orElseThrow(() -> new RuntimeException("Violation not found: " + id));
        violation.setStatus("RESOLVED");
        return repository.save(violation);
    }

    @DeleteMapping("/{id}")
    public void deleteViolation(@PathVariable Long id) {
        repository.deleteById(id);
    }

    @DeleteMapping("/resolved")
    public void clearResolved() {
        List<Violation> resolved = repository.findAll().stream()
                .filter(v -> "RESOLVED".equalsIgnoreCase(v.getStatus()))
                .toList();
        repository.deleteAll(resolved);
    }

    @DeleteMapping("/all")
    public void deleteAllViolations() {
        repository.deleteAll();
    }
}