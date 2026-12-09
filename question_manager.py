
import csv
import ast
from question import Question

class QuestionManager:

    def __init__(self, questions=None):
        self.questions = questions if questions is not None else []

    def get_questions(self):
        return self.questions

    def __str__(self):
        return str(self.questions)

    def __repr__(self):
        return repr(self.questions)

    def add_question(self, question):
        if not isinstance(question, Question):
            raise TypeError("Must be a Question object")

        if any(q.get_text() == question.get_text() for q in self.questions):
            raise ValueError("Duplicate question text")

        topic_marks = sum(
            q.get_total_marks()
            for q in self.questions
            if q.get_topic() == question.get_topic()
        )

        if topic_marks + question.get_total_marks() > 20:
            raise ValueError("Topic cannot exceed 20 marks")

        self.questions.append(question)

    def remove_question(self, question):
        if question not in self.questions:
            raise ValueError("Question not found")

        self.questions.remove(question)

    def edit_question(self, old_question, new_question):
        if old_question not in self.questions:
            raise ValueError("Old question not found")

        index = self.questions.index(old_question)
        self.questions.pop(index)

        try:
            self.add_question(new_question)
        except Exception:
            self.questions.insert(index, old_question)
            raise

    def search_by_text(self, text):
        return [q for q in self.questions if q.get_text() == text]

    def search_by_total_marks(self, total_marks):
        return [
            q for q in self.questions
            if q.get_total_marks() == total_marks
        ]

    def get_questions_by_topic_and_last_attempt(self, topic, last_attempt):
        return [
            q for q in self.questions
            if q.get_topic() == topic
            and q.get_last_attempt() == last_attempt
        ]

    def get_category_count_per_topic(self):
        result = {}

        for question in self.questions:
            topic = question.get_topic()
            result[topic] = result.get(topic, 0) + 1

        return result

    def get_total_marks_per_topic(self, topics):
        result = {}

        for topic in topics:
            result[topic] = sum(
                q.get_total_marks()
                for q in self.questions
                if q.get_topic() == topic
            )

        return result

    def get_last_attempt_count_per_topic(self):
        result = {}

        for question in self.questions:
            topic = question.get_topic()
            last_attempt = question.get_last_attempt()

            if topic not in result:
                result[topic] = {True: 0, False: 0}

            result[topic][last_attempt] += 1

        return result

    def load_from_file(self, file_name):
        with open(file_name, "r", newline="", encoding="utf-8") as file:
            reader = csv.reader(file)

            for row in reader:
                if len(row) != 6:
                    raise ValueError("Invalid CSV row")

                text = row[0]
                options = ast.literal_eval(row[1])
                answers = ast.literal_eval(row[2])
                marks_per_answer = int(row[3])
                topic = row[4]
                last_attempt = row[5].strip().lower() == "true"

                question = Question(
                    text,
                    options,
                    answers,
                    marks_per_answer,
                    topic,
                    last_attempt
                )

                self.add_question(question)

    def save_to_file(self, file_name):
        with open(file_name, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)

            for question in self.questions:
                writer.writerow([
                    question.get_text(),
                    repr(question.get_options()),
                    repr(question.get_answers()),
                    question.get_marks_per_answer(),
                    question.get_topic(),
                    question.get_last_attempt()
                ])