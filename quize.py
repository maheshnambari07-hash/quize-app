#!/usr/bin/env python3
"""
Simple CLI Quiz App
- Save questions in questions.json (auto-created)
- Take quizzes (randomized), add questions, export results

Run: python3 quiz_app.py
"""
import json
import random
import csv
import os
from datetime import datetime

QUESTIONS_FILE = "questions.json"

DEFAULT_QUESTIONS = [
    {
        "question": "What is the capital of France?",
        "options": ["Berlin", "Madrid", "Paris", "Rome"],
        "answer": 2,
        "explanation": "Paris is the capital of France.",
        "tags": ["geography"]
    },
    {
        "question": "Which language is primarily used for data analysis?",
        "options": ["C++", "Python", "HTML", "CSS"],
        "answer": 1,
        "explanation": "Python has many libraries for data analysis like pandas and numpy.",
        "tags": ["programming", "data"]
    },
    {
        "question": "Who wrote 'Romeo and Juliet'?",
        "options": ["Charles Dickens", "William Shakespeare", "Mark Twain", "Jane Austen"],
        "answer": 1,
        "explanation": "William Shakespeare wrote Romeo and Juliet.",
        "tags": ["literature"]
    }
]


def load_questions(filename=QUESTIONS_FILE):
    if os.path.exists(filename):
        with open(filename, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
                if isinstance(data, list):
                    return data
            except json.JSONDecodeError:
                print("Warning: could not decode JSON from", filename)
    # fallback
    save_questions(DEFAULT_QUESTIONS, filename)
    return DEFAULT_QUESTIONS.copy()


def save_questions(questions, filename=QUESTIONS_FILE):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(questions, f, ensure_ascii=False, indent=2)


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def prompt_enter():
    input("\nPress Enter to continue...")


def show_menu():
    clear_screen()
    print("=== QUIZ APP ===")
    print("1) Take quiz")
    print("2) Add question")
    print("3) List / Edit questions")
    print("4) Export results (CSV)")
    print("5) Reset questions to default")
    print("0) Exit")


def take_quiz(questions):
    clear_screen()
    if not questions:
        print("No questions available. Add some first.")
        prompt_enter()
        return

    try:
        n = int(input(f"How many questions? (1-{len(questions)}, Enter for all): "))
        if n <= 0 or n > len(questions):
            n = len(questions)
    except Exception:
        n = len(questions)

    try:
        rnd = input("Randomize questions? (y/n) [y]: ").strip().lower()
        randomize = (rnd != 'n')
    except Exception:
        randomize = True

    pool = questions.copy()
    if randomize:
        random.shuffle(pool)
    pool = pool[:n]

    score = 0
    answers_given = []

    for i, q in enumerate(pool, start=1):
        clear_screen()
        print(f"Question {i}/{n}")
        print(q.get('question'))
        opts = q.get('options', [])
        for idx, opt in enumerate(opts):
            print(f"  {chr(65+idx)}) {opt}")
        print("\nType the letter of your choice (or 's' to skip):")
        choice = input("Your answer: ").strip().upper()
        if choice == 'S' or choice == '':
            ans = None
            print("Skipped.")
        else:
            idx = ord(choice[0]) - 65
            if 0 <= idx < len(opts):
                ans = idx
                if idx == q.get('answer'):
                    score += 1
                    print("Correct! ✅")
                else:
                    print(f"Wrong. The correct answer was {chr(65+q.get('answer'))}) {opts[q.get('answer')]}")
            else:
                ans = None
                print("Invalid choice — counted as skipped.")

        answers_given.append({
            'question': q.get('question'),
            'given': ans,
            'correct': q.get('answer'),
            'options': opts,
            'explanation': q.get('explanation', '')
        })
        prompt_enter()

    # Results
    clear_screen()
    print("=== QUIZ RESULTS ===")
    print(f"Score: {score} / {n} ({score / n * 100:.1f}%)")
    print("\nReview:")
    for i, res in enumerate(answers_given, start=1):
        print(f"\n{i}) {res['question']}")
        opts = res['options']
        for idx, opt in enumerate(opts):
            mark = ''
            if idx == res['correct']:
                mark = ' (correct)'
            if res['given'] == idx:
                mark = mark + ' <- your choice' if mark else ' <- your choice'
            print(f"  {chr(65+idx)}) {opt}{mark}")
        if res.get('explanation'):
            print(" Explanation:", res['explanation'])

    # Option to save results
    save = input("\nSave results to CSV? (y/n) [n]: ").strip().lower()
    if save == 'y':
        fname = f"quiz_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        export_results_csv(answers_given, score, n, fname)
        print("Saved to", fname)
    prompt_enter()


def export_results_csv(answers_given, score=None, total=None, filename=None):
    if filename is None:
        filename = input("Enter filename (e.g. results.csv): ").strip()
        if not filename:
            print("Cancelled.")
            return
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['question', 'given', 'correct', 'correct_text', 'given_text', 'explanation'])
        for a in answers_given:
            given = a['given'] if a['given'] is not None else ''
            given_text = a['options'][a['given']] if a['given'] is not None else ''
            correct_text = a['options'][a['correct']] if a['correct'] is not None else ''
            writer.writerow([a['question'], given, a['correct'], correct_text, given_text, a.get('explanation', '')])
        if score is not None and total is not None:
            writer.writerow([])
            writer.writerow(['score', score, '/', total])


def add_question(questions):
    clear_screen()
    print("=== ADD QUESTION ===")
    q = input("Question text: ").strip()
    if not q:
        print("Cancelled — no question provided.")
        prompt_enter()
        return
    options = []
    print("Enter options (type a blank line to finish):")
    while True:
        opt = input(f"Option {len(options)+1}: ").strip()
        if opt == '':
            break
        options.append(opt)
    if len(options) < 2:
        print("Need at least two options. Aborting.")
        prompt_enter()
        return
    for idx, o in enumerate(options):
        print(f"  {idx+1}) {o}")
    try:
        ans = int(input(f"Which option number is correct (1-{len(options)}): ")) - 1
        if ans < 0 or ans >= len(options):
            raise ValueError
    except Exception:
        print("Invalid answer index. Aborting.")
        prompt_enter()
        return
    expl = input("Explanation (optional): ").strip()
    tags = input("Tags (comma-separated, optional): ").strip()
    tags_list = [t.strip() for t in tags.split(',')] if tags else []
    new_q = {
        'question': q,
        'options': options,
        'answer': ans,
        'explanation': expl,
        'tags': tags_list
    }
    questions.append(new_q)
    save_questions(questions)
    print("Question added and saved.")
    prompt_enter()


def list_edit_questions(questions):
    while True:
        clear_screen()
        print("=== QUESTIONS ===")
        if not questions:
            print("(no questions)")
        for i, q in enumerate(questions, start=1):
            print(f"{i}) {q.get('question')[:80]}")
        print('\nOptions:')
        print('  v <n> - view question n')
        print('  d <n> - delete question n')
        print('  q - back to main menu')
        cmd = input('Enter command: ').strip()
        if cmd.lower() == 'q':
            break
        parts = cmd.split()
        if len(parts) >= 2 and parts[0].lower() in ('v','d'):
            try:
                n = int(parts[1]) - 1
                if n < 0 or n >= len(questions):
                    raise IndexError
            except Exception:
                print("Invalid index.")
                prompt_enter()
                continue
            if parts[0].lower() == 'v':
                q = questions[n]
                clear_screen()
                print(q.get('question'))
                opts = q.get('options', [])
                for idx, opt in enumerate(opts):
                    mark = ' (correct)' if idx == q.get('answer') else ''
                    print(f"  {chr(65+idx)}) {opt}{mark}")
                if q.get('explanation'):
                    print('\nExplanation:', q.get('explanation'))
                prompt_enter()
            else:  # delete
                confirm = input(f"Delete question {n+1}? (y/n): ").strip().lower()
                if confirm == 'y':
                    questions.pop(n)
                    save_questions(questions)
                    print("Deleted.")
                else:
                    print("Cancelled.")
                prompt_enter()
        else:
            print("Unknown command.")
            prompt_enter()


def reset_to_default():
    confirm = input("Are you sure you want to reset questions to the bundled defaults? (y/n): ").strip().lower()
    if confirm == 'y':
        save_questions(DEFAULT_QUESTIONS)
        print("Reset to default questions.")
    else:
        print("Cancelled.")
    prompt_enter()


def main():
    questions = load_questions()
    while True:
        show_menu()
        choice = input("Choose: ").strip()
        if choice == '1':
            take_quiz(questions)
            questions = load_questions()  # reload in case they were edited
        elif choice == '2':
            add_question(questions)
            questions = load_questions()
        elif choice == '3':
            list_edit_questions(questions)
            questions = load_questions()
        elif choice == '4':
            # quick export of all questions as CSV for study
            fname = input("Export filename (e.g. all_questions.csv): ").strip()
            if not fname:
                print("Cancelled.")
                prompt_enter()
            else:
                rows = []
                for q in questions:
                    rows.append({
                        'question': q.get('question'),
                        'options': ' | '.join(q.get('options', [])),
                        'answer': q.get('answer'),
                        'explanation': q.get('explanation', '')
                    })
                # write CSV
                with open(fname, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerow(['question', 'options', 'answer', 'explanation'])
                    for r in rows:
                        writer.writerow([r['question'], r['options'], r['answer'], r['explanation']])
                print("Exported to", fname)
                prompt_enter()
        elif choice == '5':
            reset_to_default()
            questions = load_questions()
        elif choice == '0':
            print("Goodbye!")
            break
        else:
            print("Unknown choice.")
            prompt_enter()


if __name__ == '__main__':
    main()
