from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
import json

# Charger les questions depuis le fichier JSON
def load_questions():
    with open("questions.json", "r", encoding="utf-8") as f:
        return json.load(f)

def save_questions(data):
    with open("questions.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

questions_data = load_questions()


class ObjectiveQuiz(App):
    def __init__(self):
        super().__init__()
        self.questions = []
        self.current_question = 0
        self.score = 0
        self.selected_option = None
        self.theme = None

    def build(self):
        self.layout = BoxLayout(orientation='vertical', spacing=10, padding=20)
        
        # Choix du thème
        self.theme_spinner = Spinner(
            text='Choisir un thème',
            values=list(questions_data.keys()),
            size_hint=(1, 0.2)
        )
        self.theme_spinner.bind(text=self.select_theme)
        self.layout.add_widget(self.theme_spinner)

        # Section quiz / création
        self.quiz_box = BoxLayout(orientation='vertical', spacing=10)
        self.layout.add_widget(self.quiz_box)

        return self.layout

    def select_theme(self, spinner, text):
        self.theme = text
        if self.theme == "personnalisé":
            self.custom_questions = []  # Liste temporaire pour stocker les nouvelles questions
            self.show_custom_question_input()
        else:
            self.questions = questions_data.get(self.theme, [])
            self.current_question = 0
            self.score = 0
            self.show_question()

    def show_custom_question_input(self):
        self.quiz_box.clear_widgets()
        self.inputs = []

        # Input pour la question
        self.quiz_box.add_widget(Label(text="Question :", font_size=18))
        self.question_input = TextInput(multiline=False)
        self.quiz_box.add_widget(self.question_input)

        # Inputs pour les options
        for i in range(4):
            self.quiz_box.add_widget(Label(text=f"Option {i+1} :", font_size=16))
            opt_input = TextInput(multiline=False)
            self.inputs.append(opt_input)
            self.quiz_box.add_widget(opt_input)

        # Input pour la bonne réponse
        self.quiz_box.add_widget(Label(text="Bonne réponse :", font_size=16))
        self.correct_input = TextInput(hint_text="Ex: Option1", multiline=False)
        self.quiz_box.add_widget(self.correct_input)

        # Boutons pour ajouter question ou lancer quiz
        btn_box = BoxLayout(size_hint=(1, 0.2))
        add_btn = Button(text="Ajouter cette question")
        add_btn.bind(on_press=self.add_custom_question)
        start_btn = Button(text="Lancer le quiz")
        start_btn.bind(on_press=self.start_custom_quiz)
        btn_box.add_widget(add_btn)
        btn_box.add_widget(start_btn)
        self.quiz_box.add_widget(btn_box)

    def add_custom_question(self, instance):
        question_text = self.question_input.text
        options = [inp.text for inp in self.inputs]
        correct = self.correct_input.text

        if not question_text or not all(options) or not correct:
            self.quiz_box.add_widget(Label(text="Tous les champs sont obligatoires !", color=(1,0,0,1)))
            return

        new_question = {"question": question_text, "option": options, "correct_answer": correct}
        self.custom_questions.append(new_question)

        # Réinitialiser les champs pour ajouter une autre question
        self.question_input.text = ""
        for inp in self.inputs:
            inp.text = ""
        self.correct_input.text = ""

        self.quiz_box.add_widget(Label(text="Question ajoutée ! Vous pouvez en ajouter une autre.", color=(0,1,0,1)))

    def start_custom_quiz(self, instance):
        # Ajouter les questions personnalisées dans le JSON global
        questions_data["personnalisé"].extend(self.custom_questions)
        save_questions(questions_data)

        self.questions = questions_data["personnalisé"]
        self.current_question = 0
        self.score = 0
        self.show_question()

    def show_question(self):
        self.quiz_box.clear_widgets()
        q = self.questions[self.current_question]

        self.question_label = Label(text=q["question"], font_size=22)
        self.quiz_box.add_widget(self.question_label)

        self.option_buttons = []
        for option in q["option"]:
            btn = Button(text=option, font_size=18)
            btn.bind(on_press=self.select_option)
            self.option_buttons.append(btn)
            self.quiz_box.add_widget(btn)

        self.feedback_label = Label(text="", font_size=18)
        self.quiz_box.add_widget(self.feedback_label)

        self.next_button = Button(text="Suivant", size_hint=(1, 0.2), font_size=18)
        self.next_button.bind(on_press=self.next_question)
        self.next_button.disabled = True
        self.quiz_box.add_widget(self.next_button)

    def select_option(self, instance):
        self.selected_option = instance.text
        correct_answer = self.questions[self.current_question]["correct_answer"]

        for btn in self.option_buttons:
            btn.disabled = True

        if self.selected_option == correct_answer:
            self.feedback_label.text = "Bonne réponse !"
            self.score += 1
        else:
            self.feedback_label.text = f"Mauvaise réponse ! (Bonne : {correct_answer})"

        self.next_button.disabled = False

    def next_question(self, instance):
        self.current_question += 1
        if self.current_question < len(self.questions):
            self.show_question()
        else:
            self.show_result()

    def show_result(self):
        self.quiz_box.clear_widgets()
        result_label = Label(text=f"Quiz terminé !\nScore = {self.score}/{len(self.questions)}", font_size=24)
        self.quiz_box.add_widget(result_label)


if __name__ == '__main__':
    ObjectiveQuiz().run()
