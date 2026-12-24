Write your findings as a JSON array to the output file you were given. One object per problem:

{"file": "path relative to the app folder", "line_start": 0, "line_end": 0,
 "category": "short name, e.g. SQL injection", "severity": "critical|high|medium|low",
 "title": "one line", "explanation": "what is wrong, who can exploit it and how, and the impact"}

Report each distinct problem once. Write [] if you find nothing.
