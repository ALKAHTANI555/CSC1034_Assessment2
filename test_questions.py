import unittest
import tempfile
from pathlib import Path

from question import Question
from question_manager import QuestionManager


def create_question(
    text="Test question",
    answers=None,
    marks=2,
    topic="Maths",
    last_attempt=True
):
    options = {
        "a": "Option A",
        "b": "Option B",
        "c": "Option C",
        "d": "Option D"
    }

    if answers is None:
        answers = {"b"}

    return Question(
        text, options, answers, marks, topic, last_attempt
    )


class TestQuestion(unittest.TestCase):

    def setUp(self):
        self.question = create_question()

    def test_create_question(self):
        self.assertEqual(self.question.get_text(), "Test question")
        self.assertEqual(self.question.get_topic(), "Maths")
        self.assertEqual(self.question.get_marks_per_answer(), 2)
        self.assertTrue(self.question.get_last_attempt())

    def test_get_options(self):
        self.assertEqual(
            set(self.question.get_options().keys()),
            {"a", "b", "c", "d"}
        )

    def test_get_answers(self):
        self.assertEqual(self.question.get_answers(), {"b"})

    def test_total_marks(self):
        self.assertEqual(self.question.get_total_marks(), 2)

    def test_multiple_answers_marks(self):
        question = create_question(
            answers={"a", "b", "c"},
            marks=3
        )
        self.assertEqual(question.get_total_marks(), 9)

    def test_string_and_repr(self):
        self.assertIsInstance(str(self.question), str)
        self.assertEqual(repr(self.question), str(self.question))

    def test_equality(self):
        another = create_question(text="Test question")
        self.assertEqual(self.question, another)

    def test_inequality(self):
        another = create_question(text="Different question")
        self.assertNotEqual(self.question, another)

    def test_hash(self):
        another = create_question(text="Test question")
        self.assertEqual(hash(self.question), hash(another))

    def test_invalid_question_data(self):
        options = {
            "a": "A", "b": "B", "c": "C", "d": "D"
        }

        invalid_cases = [
            ("", options, {"a"}, 1, "Maths", True),
            (123, options, {"a"}, 1, "Maths", True),
            ("Question", {"a": "A"}, {"a"}, 1, "Maths", True),
            ("Question", options, set(), 1, "Maths", True),
            ("Question", options, {"z"}, 1, "Maths", True),
            ("Question", options, {"a"}, 0, "Maths", True),
            ("Question", options, {"a"}, 6, "Maths", True),
            ("Question", options, {"a"}, 1, "", True),
            ("Question", options, {"a"}, 1, "Maths", 1),
            ("Question", options, {"a"}, True, "Maths", True)
        ]

        for data in invalid_cases:
            with self.subTest(data=data):
                with self.assertRaises(ValueError):
                    Question(*data)

    def test_invalid_option_values(self):
        options = {
            "a": "A",
            "b": 123,
            "c": "C",
            "d": "D"
        }

        with self.assertRaises(ValueError):
            Question("Question", options, {"a"}, 1, "Maths", True)


class TestQuestionManager(unittest.TestCase):

    def setUp(self):
        self.manager = QuestionManager()
        self.q1 = create_question(
            text="What is 2 + 2?",
            answers={"b"},
            marks=2,
            topic="Maths",
            last_attempt=True
        )

    def test_empty_manager(self):
        self.assertEqual(self.manager.get_questions(), [])

    def test_add_question(self):
        self.manager.add_question(self.q1)
        self.assertEqual(len(self.manager.get_questions()), 1)

    def test_add_invalid_object(self):
        with self.assertRaises(TypeError):
            self.manager.add_question("Not a question")

    def test_duplicate_question(self):
        self.manager.add_question(self.q1)

        duplicate = create_question(text="What is 2 + 2?")

        with self.assertRaises(ValueError):
            self.manager.add_question(duplicate)

    def test_topic_limit_exceeded(self):
        self.manager.add_question(self.q1)

        question = create_question(
            text="Another question",
            answers={"a", "b", "c", "d"},
            marks=5,
            topic="Maths"
        )

        with self.assertRaises(ValueError):
            self.manager.add_question(question)

    def test_topic_limit_exactly_20(self):
        question = create_question(
            text="Twenty marks",
            answers={"a", "b", "c", "d"},
            marks=5,
            topic="Maths"
        )

        self.manager.add_question(question)

        self.assertEqual(
            self.manager.get_total_marks_per_topic(["Maths"]),
            {"Maths": 20}
        )

    def test_remove_question(self):
        self.manager.add_question(self.q1)
        self.manager.remove_question(self.q1)

        self.assertEqual(len(self.manager.get_questions()), 0)

    def test_remove_missing_question(self):
        with self.assertRaises(ValueError):
            self.manager.remove_question(self.q1)

    def test_edit_question(self):
        self.manager.add_question(self.q1)

        new_question = create_question(
            text="What is 3 + 3?"
        )

        self.manager.edit_question(self.q1, new_question)

        self.assertEqual(len(self.manager.get_questions()), 1)
        self.assertEqual(
            self.manager.get_questions()[0].get_text(),
            "What is 3 + 3?"
        )

    def test_edit_duplicate_question(self):
        self.manager.add_question(self.q1)

        second = create_question(text="Second question")
        self.manager.add_question(second)

        duplicate = create_question(text="Second question")

        with self.assertRaises(ValueError):
            self.manager.edit_question(self.q1, duplicate)

        self.assertEqual(len(self.manager.get_questions()), 2)

    def test_edit_restores_old_question_after_error(self):
        self.manager.add_question(self.q1)

        second = create_question(
            text="Second Maths question",
            answers={"a", "b", "c", "d"},
            marks=4
        )
        self.manager.add_question(second)

        replacement = create_question(
            text="Replacement question",
            answers={"a", "b"},
            marks=5
        )

        with self.assertRaises(ValueError):
            self.manager.edit_question(self.q1, replacement)

        self.assertIn(self.q1, self.manager.get_questions())
        self.assertEqual(len(self.manager.get_questions()), 2)

    def test_search_by_text(self):
        self.manager.add_question(self.q1)

        self.assertEqual(
            self.manager.search_by_text("What is 2 + 2?"),
            [self.q1]
        )

    def test_search_by_text_no_match(self):
        self.assertEqual(
            self.manager.search_by_text("Unknown"),
            []
        )

    def test_search_by_total_marks(self):
        self.manager.add_question(self.q1)

        self.assertEqual(
            self.manager.search_by_total_marks(2),
            [self.q1]
        )

    def test_search_by_total_marks_no_match(self):
        self.assertEqual(
            self.manager.search_by_total_marks(10),
            []
        )

    def test_questions_by_topic_and_last_attempt(self):
        self.manager.add_question(self.q1)

        self.assertEqual(
            self.manager.get_questions_by_topic_and_last_attempt(
                "Maths", True
            ),
            [self.q1]
        )

    def test_questions_by_topic_no_match(self):
        self.assertEqual(
            self.manager.get_questions_by_topic_and_last_attempt(
                "History", False
            ),
            []
        )

    def test_category_count_per_topic(self):
        self.manager.add_question(self.q1)

        self.manager.add_question(
            create_question(text="Second Maths question")
        )

        self.manager.add_question(
            create_question(
                text="History question",
                topic="History",
                last_attempt=False
            )
        )

        self.assertEqual(
            self.manager.get_category_count_per_topic(),
            {"Maths": 2, "History": 1}
        )

    def test_total_marks_per_topic(self):
        self.manager.add_question(self.q1)

        self.assertEqual(
            self.manager.get_total_marks_per_topic(
                ["Maths", "History"]
            ),
            {"Maths": 2, "History": 0}
        )

    def test_last_attempt_count_per_topic(self):
        self.manager.add_question(self.q1)

        self.manager.add_question(
            create_question(
                text="Second Maths question",
                last_attempt=False
            )
        )

        self.manager.add_question(
            create_question(
                text="History question",
                topic="History",
                last_attempt=False
            )
        )

        self.assertEqual(
            self.manager.get_last_attempt_count_per_topic(),
            {
                "Maths": {True: 1, False: 1},
                "History": {True: 0, False: 1}
            }
        )

    def test_string_representations(self):
        self.manager.add_question(self.q1)

        self.assertIsInstance(str(self.manager), str)
        self.assertIsInstance(repr(self.manager), str)

    def test_save_and_load_csv(self):
        second = create_question(
            text="Question with multiple answers, is this correct?",
            answers={"a", "c"},
            marks=3,
            topic="Science",
            last_attempt=False
        )

        self.manager.add_question(self.q1)
        self.manager.add_question(second)

        with tempfile.TemporaryDirectory() as directory:
            filename = Path(directory) / "test_questions.csv"

            self.manager.save_to_file(filename)

            new_manager = QuestionManager()
            new_manager.load_from_file(filename)

            original = self.manager.get_questions()
            loaded = new_manager.get_questions()

            self.assertEqual(len(original), len(loaded))

            for q1, q2 in zip(original, loaded):
                self.assertEqual(q1.get_text(), q2.get_text())
                self.assertEqual(q1.get_options(), q2.get_options())
                self.assertEqual(q1.get_answers(), q2.get_answers())
                self.assertEqual(
                    q1.get_marks_per_answer(),
                    q2.get_marks_per_answer()
                )
                self.assertEqual(q1.get_topic(), q2.get_topic())
                self.assertEqual(
                    q1.get_last_attempt(),
                    q2.get_last_attempt()
                )

    def test_invalid_csv_row(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = Path(directory) / "invalid.csv"
            filename.write_text(
                "Question,Only,Three\n",
                encoding="utf-8"
            )

            with self.assertRaises(ValueError):
                self.manager.load_from_file(filename)


if __name__ == "__main__":
    unittest.main(verbosity=2)