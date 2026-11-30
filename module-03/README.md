# Mystery Archives — a RAG System for Gravity Falls

## Main Idea

Mystery Archives is a question-answering system about the animated series _Gravity Falls_. The user asks questions about episodes, characters, locations, creatures, artifacts, and hidden messages. The system finds relevant fragments in its own knowledge base and uses them to build an answer.

The main goal is answers with sources. Each answer should point to specific episodes (season, episode number, and title) and to the text fragments that support it. If the knowledge base has no answer, the system should say so and not invent facts.

## Example Questions

- In which episode did Dipper discover Journal 3?
- Which clues foreshadowed the identity of the Author?
- In which episodes does Bill Cipher appear?
- How are the events of _Not What He Seems_ and _A Tale of Two Stans_ connected?

## Data Source

The data comes from the [Gravity Falls Wiki](https://gravityfalls.fandom.com/) on Fandom. The wiki text is available under the [CC BY-SA](https://www.fandom.com/licensing) license. The wiki is a community-edited source, so it may contain errors or gaps.
