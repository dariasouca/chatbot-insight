# The people test

Does a real person find the answer more useful, for a question they really have?

1. **Collect questions.** Ask 10 or more people for 3 to 5 questions of their own. Copy [`questions_example.yaml`](questions_example.yaml) to `people/private/<name>.yaml` for each person. Tell them that their questions go to the Anthropic API, and that you can read their questions and answers.
2. **Make the pages:** `python -m insightbot.people make people/private/*.yaml`
3. **Send each person their page** (`<name>.html`). They open it in a browser on a computer, compare two answers per question without knowing where they come from, and send back the small file it saves. **Don't send the `.key.json` file.**
4. **Collect the files** in `people/private/answers/`, one name per person, for example `anna.json`.
5. **Read the result:** `python -m insightbot.people score people/private/answers/*.json`

Don't tell anyone beforehand which kind of answer you hope for. `people/private/` is never uploaded to GitHub.
