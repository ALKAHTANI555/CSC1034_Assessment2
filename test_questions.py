
import unittest
import os

from question import Question
from question_manager import QuestionManager

class TestQuestionManager(unittest.TestCase):

    def setUp(self):
        self.q1 = Question(
            "What is 2 + 2?",
            {"a": "3", "b": "4", "c": "5", "d": "6"},
            {"b"},
            2,
            "Maths",
            True
        )

        self.manager = QuestionManager()

    def test_add_question(self):
        self.manager.add_question(self.q1)
        self.assertEqual(len(self.manager.get_questions()), 1)

    def test_duplicate_question(self):
        self.manager.add_question(self.q1)
        with self.assertRaises(ValueError):
            self.manager.add_question(self.q1)

    def test_topic_limit(self):
        q = Question(
            "Question 2",
            {"a": "A", "b": "B", "c": "C", "d": "D"},
            {"a", "b", "c", "d"},
            5,
            "Maths",
            False
        )
        self.manager.add_question(self.q1)

        with self.assertRaises(ValueError):
            self.manager.add_question(q)

    def test_search_text(self):
        self.manager.add_question(self.q1)
        self.assertEqual(
            self.manager.search_by_text("What is 2 + 2?"),
            [self.q1]
        )

    def test_topic_count(self):
        self.manager.add_question(self.q1)
        self.assertEqual(
            self.manager.get_category_count_per_topic(),
            {"Maths": 1}
        )

    def test_total_marks(self):
        self.manager.add_question(self.q1)
        self.assertEqual(
            self.manager.get_total_marks_per_topic(["Maths"]),
            {"Maths": 2}
        )

    def test_save_and_load_csv(self):
        filename = "test_questions.csv"

        self.manager.add_question(self.q1)
        self.manager.save_to_file(filename)

        new_manager = QuestionManager()
        new_manager.load_from_file(filename)

        self.assertEqual(len(new_manager.get_questions()), 1)

        os.remove(filename)

if __name__ == "__main__":
    unittest.main()