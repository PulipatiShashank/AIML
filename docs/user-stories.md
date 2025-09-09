# User Personas and Stories

## Personas
1. Citizen (Non-expert)
   - Needs quick, plain-language guidance about rights and procedures
   - Uses a Windows laptop, no coding background
2. Student (Learner)
   - Studies the Constitution; wants fast lookups with references
   - Values citations and concise explanations
3. Paralegal/Volunteer (Helper)
   - Assists others; needs steps and relevant Articles quickly
   - Prefers copyable answers and source links

## Top User Stories
1. As a Citizen, I want to ask a natural-language question so that I can understand my rights and the steps to take.
   - Acceptance: I get a brief answer, a numbered list of steps, and 2+ citations.
2. As a Citizen, I want to see where the answer comes from so that I can trust it.
   - Acceptance: Each answer shows Article/Part, page number, and a quote.
3. As a Student, I want to search for specific Articles or terms so that I can study efficiently.
   - Acceptance: A query like “Article 21” returns definition and context with citations.
4. As a Paralegal, I want to copy the steps and citations so that I can share them.
   - Acceptance: An answer is copy-friendly; citations are displayed and expandable.
5. As a Citizen, I want the app to work offline so that I can use it anywhere.
   - Acceptance: After first setup, queries work without internet.

## Edge Cases
- No PDF ingested → prompt to ingest
- Vague queries → ask for clarification or provide alternatives
- Large/complex queries → still respond with a succinct summary + details

## Non-Goals in Stories
- Real-time legal updates
- Advice beyond the Constitution without additional sources

## Example Scenarios
- Detention: “Police detained me without reason; what can I do?”
- Expression: “What are my rights about peaceful protest?”
- Privacy: “When can the state search my home?” 