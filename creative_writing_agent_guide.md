# Guide: Building a State-of-the-Art Creative Writing Agent

## Introduction

This document outlines the steps to evolve a basic tool-using AI into a sophisticated, "state-of-the-art" creative writing partner. The goal is to create an agent that can collaborate on, generate, revise, and manage creative writing projects.

The core architecture relies on three components:
1.  **A Large Language Model (LLM):** The generative brain (e.g., Google's Gemini).
2.  **A Tool Belt:** A collection of Python functions the LLM can execute to interact with the world.
3.  **An Orchestrator:** The main application loop that manages the conversation, calls the LLM, and executes tools.

---

## Step 1: The Foundation (Your Current Setup)

You already have the core engine. It can take a user prompt, have the LLM select a tool, and execute it. This is the perfect starting point.

-   **Current Workflow:** `User Prompt` -> `LLM Chooses Tool` -> `Python Executes Tool`

## Step 2: The "Writer's Room" - Essential Tools

A great writing agent needs a versatile set of tools. You can implement each of these as a Python function with a corresponding schema, just like your `write_file` function.

### File Management Tools
-   `write_file(file_path, content)`: Save new work. *(You have this)*
-   `read_file(file_path)`: Read an existing file for context (e.g., to review a chapter before starting the next).
-   `append_to_file(file_path, content)`: Add content to an existing file (e.g., adding a new scene to a chapter).
-   `list_files(directory_path)`: See all the files in the project.

### Core Writing & Editing Tools
-   `generate_prose(prompt, style_guide)`: The primary creative engine. This function prompts the LLM to generate a piece of text (a scene, a chapter, a poem) based on a prompt and an optional style guide (e.g., "tone: suspenseful, third-person limited POV").
-   `revise_text(text, instruction)`: An essential editing tool. It takes a piece of text and a revision instruction (e.g., "Make this paragraph more concise," "Change the dialogue to sound more archaic").
-   `generate_outline(topic, structure_points)`: A planning tool to brainstorm and structure a story. It could generate a plot outline based on a topic and requested structural elements (e.g., "three-act structure," "hero's journey").

### Research & Inspiration Tools
-   `web_search(query)`: A state-of-the-art agent needs to be able to research. This tool allows the agent to look up facts, names, concepts, or inspiration. For example: `"What were common names for women in 18th century England?"`

## Step 3: The "Director" - Advanced Orchestration

This is what elevates the agent from a simple tool-caller to an intelligent partner. Your main application logic needs to be enhanced.

### 1. Handle Mixed Responses
The orchestrator must handle both **tool calls** and **direct text responses** from the LLM. If the LLM returns creative text instead of a function call, the orchestrator should present it to the user and ask what to do next.

### 2. Multi-Step Task Execution
The agent should be able to break down complex requests into a sequence of tool calls.
-   **User:** `"Research the Apollo 11 mission and write a short story about it."`
-   **Agent's Plan:**
    1.  Call `web_search("Apollo 11 mission summary")`.
    2.  Call `generate_prose()` using the search results as context.
    3.  Call `write_file()` to save the story.

### 3. Contextual Memory
A writer needs to remember the story.
-   **Short-Term Memory:** Keep a history of the current session's conversation.
-   **Long-Term Memory (The "Story Bible"):** Create a dedicated file (e.g., `story_bible.json`) to store key details. Create tools to manage it:
    -   `update_story_bible(character_name, details)`
    -   `get_story_bible()`
    -   The agent can read this file for context before writing a new scene to ensure consistency.

## Step 4: The "Muse" - Advanced Prompting

The quality of your agent's output is directly tied to the quality of your prompts.

-   **System Prompt:** Define the agent's persona and overall goal with a powerful system prompt. "You are a world-class creative writing assistant. Your goal is to collaborate with the user to create compelling stories. Be proactive, offer suggestions, and help manage the project."
-   **Chain-of-Thought:** For complex tasks, instruct the model to "think step by step" in its internal monologue before producing the final output. This improves reasoning.

## Step 5: A Sample Collaborative Workflow

Here’s how these pieces come together:

1.  **User:** `"Let's start a new fantasy story."`
2.  **Agent:** `"Exciting! What's the core concept?"`
3.  **User:** `"A young wizard who can't control their magic."`
4.  **Agent:** (Calls `generate_outline`) `->` (Calls `write_file`) `"I've drafted a potential three-act structure and saved it to 'outline.md'. Shall we review it, or should I start writing the first scene of Chapter 1?"`
5.  **User:** `"Write the first scene."`
6.  **Agent:** (Calls `generate_prose`) `->` (Calls `write_file`) `"The first scene is written and saved to 'chapter1.md'. I've focused on showing the wizard's chaotic magic in a low-stakes environment. Let me know if you'd like to revise it!"`