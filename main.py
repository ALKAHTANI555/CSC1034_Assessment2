from question import Question
from question_manager import QuestionManager

q1 = Question(
    "What is 2 + 2?",
    {"a": "3", "b": "4", "c": "5", "d": "6"},
    {"b"},
    2,
    "Maths",
    True
)

manager = QuestionManager()
manager.add_question(q1)

print(manager.get_questions())
print(manager.get_category_count_per_topic())
print(manager.get_total_marks_per_topic(["Maths"]))