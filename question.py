
class Question:

    def __init__(self, text, options, answers, marks_per_answer, topic, last_attempt):
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Question text must not be empty")

        if not isinstance(options, dict) or set(options.keys()) != {"a", "b", "c", "d"}:
            raise ValueError("Options must contain a, b, c and d")

        if not all(isinstance(v, str) for v in options.values()):
            raise ValueError("Option values must be strings")

        if not isinstance(answers, set) or not answers:
            raise ValueError("Answers must be a non-empty set")

        if not answers.issubset(options.keys()):
            raise ValueError("Answers must be valid option keys")

        if type(marks_per_answer) != int or not 1 <= marks_per_answer <= 5:
            raise ValueError("Marks must be between 1 and 5")

        if not isinstance(topic, str) or not topic.strip():
            raise ValueError("Topic must not be empty")

        if type(last_attempt) != bool:
            raise ValueError("last_attempt must be True or False")

        self.text = text
        self.options = options.copy()
        self.answers = answers.copy()
        self.marks_per_answer = marks_per_answer
        self.topic = topic
        self.last_attempt = last_attempt

    def get_text(self):
        return self.text

    def get_options(self):
        return self.options

    def get_answers(self):
        return self.answers

    def get_marks_per_answer(self):
        return self.marks_per_answer

    def get_topic(self):
        return self.topic

    def get_last_attempt(self):
        return self.last_attempt

    def get_total_marks(self):
        return len(self.answers) * self.marks_per_answer

    def __str__(self):
        return f"{self.text},{self.options},{self.answers},{self.marks_per_answer},{self.topic},{self.last_attempt}"

    def __repr__(self):
        return self.__str__()

    def __eq__(self, other):
        if not isinstance(other, Question):
            return False
        return self.text == other.text

    def __hash__(self):
        return hash(self.text)
