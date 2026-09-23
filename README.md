# Hospital Appointment Management Repository

This repository contains my work for Stream B (AI-native development) using the Hospital Appointment Management domain.

## Traceability Rule

Any code committed to this repository should be traceable to both the specification that defined the requirement and the prompt that was used while working with AI tools.

I believe this is important because a prompt alone does not fully explain how a feature was built. AI-generated output can change over time, even when the same prompt is used. Keeping the specification, prompt, and final committed implementation together makes it easier to review decisions, understand why something was built, and verify that the final result matches the original requirement.

For this project, the specification also contains domain-specific rules that an AI model would not automatically know, such as avoiding double-booked appointments, managing doctor availability, and handling appointment status correctly. These requirements are part of what makes the software correct for the domain.

### specs/

Contains written specifications for tasks before implementation begins. Each specification describes the intended behaviour and requirements of a feature.

### prompts/

Contains prompts used while working with AI-assisted development tools. These are kept for reference and traceability.

### MISLED.md

Contains a running log of incorrect assumptions, misleading AI responses, mistakes, and lessons learned during development.

### NOTES.md

Contains observations, comparisons, training notes, and responses to learning activities completed during the training program.
