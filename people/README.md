# The people test

Does a real person find the answer more useful, for a question they really have?

**Compared:** the plain chatbot (A) and "usual answer first" (C). **The rule:** C is more useful if the 95% interval of its wins is above 50%, with at least 10 people. With only 10 people, C has to win roughly two thirds of the time for that. More people make the test sharper.

## 1. Invite people

Aim for 12 to 15, because some won't finish. Text to copy:

> Hi! I'm testing two chatbots and need real questions from real people. Could you send me 3 to 5 questions you actually have right now, where you'd like some advice? Please write a few sentences about your situation for each one, the way you would type it into a chatbot.
>
> Later you'll get a page with two answers to each question, and you choose which one helps you more. That takes about 10 minutes, on a computer.
>
> Good to know: I can read your questions and choices, and the questions are sent to an AI service (Anthropic) to get the answers. So please leave out names and anything private. I'll only publish the overall numbers, not your questions. You can stop at any time.

**Don't say which kind of answer you hope for,** or that one bot looks for special details. Don't pick or improve the questions.

## 2. Save the questions

One text file per person in `people/private/`, for example `people/private/anna.txt`. Paste the questions and put a line with `---` between them, as in [`questions_example.txt`](questions_example.txt). This folder is never uploaded to GitHub.

## 3. Make the pages

```bash
python -m insightbot.people make people/private/*.txt
```

People who already have a page are skipped, so you can run it again when more questions arrive.

## 4. Send each person their page

Only the `.html` file. **Never the `.key.json` file,** and don't open it yourself before everyone is done. People open the page on a computer, choose, click "Save my answers" and send back the small file.

## 5. Collect the files

Put them in `people/private/answers/`.

## 6. Read the result, once, when everyone has answered

```bash
python -m insightbot.people score people/private/answers/*.json
```

Its output contains no names and no questions.
