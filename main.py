from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.animation import Animation
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
import json
import random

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
        self.custom_questions = []

    def build(self):
        self.layout = BoxLayout(orientation='vertical', spacing=10, padding=20)
        self.show_menu()
        return self.layout

    def show_menu(self):
        """Affiche le menu principal"""
        self.layout.clear_widgets()
        
        # Titre
        title = Label(text="InterPy_Quiz", font_size=48, bold=True, size_hint_y=0.3)
        title.opacity = 0
        self.layout.add_widget(title)
        anim = Animation(opacity=1, duration=0.8)
        anim.start(title)

        # Conteneur des boutons
        btn_box = BoxLayout(orientation='vertical', spacing=20, size_hint_y=0.7)

        # Bouton Jouer
        play_btn = Button(text="Jouer", font_size=24, size_hint_y=0.25)
        play_btn.bind(on_press=self.show_theme_selection)
        play_btn.opacity = 0
        btn_box.add_widget(play_btn)
        anim = Animation(opacity=1, duration=0.6)
        anim.start(play_btn)

        # Bouton Mode Personnalisé
        custom_btn = Button(text="Mode Personnalisé", font_size=24, size_hint_y=0.25)
        custom_btn.bind(on_press=self.start_custom_mode)
        custom_btn.opacity = 0
        btn_box.add_widget(custom_btn)
        anim = Animation(opacity=1, duration=0.7)
        anim.start(custom_btn)

        # Bouton Quitter
        quit_btn = Button(text="Quitter", font_size=24, size_hint_y=0.25)
        quit_btn.bind(on_press=self.quit_app)
        quit_btn.opacity = 0
        btn_box.add_widget(quit_btn)
        anim = Animation(opacity=1, duration=0.8)
        anim.start(quit_btn)

        self.layout.add_widget(btn_box)

    def start_custom_mode(self, instance):
        """Lance le mode personnalisé"""
        self.custom_questions = []
        self.show_custom_question_input()

    def show_theme_selection(self, instance):
        """Affiche la sélection du thème pour jouer"""
        self.layout.clear_widgets()

        # Titre
        title = Label(text="Choisir un thème", font_size=32, size_hint_y=0.2)
        self.layout.add_widget(title)

        # ScrollView pour afficher les thèmes avec le nombre de questions
        scroll = ScrollView(size_hint=(1, 0.6))
        theme_box = GridLayout(cols=1, spacing=10, size_hint_y=None, padding=10)
        theme_box.bind(minimum_height=theme_box.setter('height'))

        for theme in questions_data.keys():
            # Exclure le thème "personnalisé"
            if theme == "personnalisé":
                continue
                
            num_questions = len(questions_data[theme])
            # Créer un BoxLayout pour chaque thème
            theme_item = BoxLayout(size_hint_y=None, height=60, spacing=10)
            
            # Bouton du thème
            theme_btn = Button(text=theme, font_size=18)
            theme_btn.bind(on_press=lambda x, t=theme: self.select_theme_directly(t))
            theme_item.add_widget(theme_btn)
            
            # Label du nombre de questions
            count_label = Label(
                text=f"{num_questions} Q", 
                font_size=16, 
                size_hint_x=0.2,
                bold=True
            )
            theme_item.add_widget(count_label)
            
            theme_box.add_widget(theme_item)

        scroll.add_widget(theme_box)
        self.layout.add_widget(scroll)

        # Boutons d'action
        btn_box = BoxLayout(size_hint=(1, 0.2), spacing=10)
        
        play_btn = Button(text="Retour", font_size=18)
        play_btn.bind(on_press=lambda x: self.show_menu())
        btn_box.add_widget(play_btn)

        self.layout.add_widget(btn_box)

    def select_theme_and_show(self, theme):
        """Sélectionne le thème et lance le quiz"""
        self.theme = theme
        self.questions = questions_data.get(self.theme, [])
        self.current_question = 0
        self.score = 0
        
        if len(self.questions) > 0:
            self.show_question()
        else:
            self.show_menu()

    def show_theme_list(self, instance):
        """Affiche la liste des thèmes disponibles"""
        self.layout.clear_widgets()

        # Titre
        title = Label(text="Thèmes disponibles", font_size=32, size_hint_y=0.15)
        self.layout.add_widget(title)

        # ScrollView pour les thèmes
        scroll = ScrollView()
        theme_box = GridLayout(cols=1, spacing=10, size_hint_y=None)
        theme_box.bind(minimum_height=theme_box.setter('height'))

        for theme in questions_data.keys():
            btn = Button(text=f"{theme} ({len(questions_data[theme])} questions)", font_size=18, size_hint_y=None, height=60)
            btn.bind(on_press=lambda x, t=theme: self.select_theme_directly(t))
            theme_box.add_widget(btn)

        scroll.add_widget(theme_box)
        self.layout.add_widget(scroll)

        # Bouton retour
        back_btn = Button(text="Retour", font_size=18, size_hint_y=0.1)
        back_btn.bind(on_press=lambda x: self.show_menu())
        self.layout.add_widget(back_btn)

    def select_theme_directly(self, theme):
        """Sélectionne un thème et lance le quiz"""
        self.theme = theme
        self.questions = questions_data.get(self.theme, []).copy()
        # Mélanger aléatoirement les questions
        random.shuffle(self.questions)
        self.current_question = 0
        self.score = 0
        
        if len(self.questions) > 0:
            self.show_question()
        else:
            self.show_menu()

    def start_quiz(self, instance):
        """Lance le quiz avec le thème sélectionné"""
        if self.theme_spinner.text == 'Sélectionnez un thème':
            return

        self.theme = self.theme_spinner.text
        if self.theme == "personnalisé":
            self.custom_questions = []
            self.show_custom_question_input()
        else:
            self.questions = questions_data.get(self.theme, [])
            self.current_question = 0
            self.score = 0
            
            if len(self.questions) > 0:
                self.show_question()
            else:
                self.show_menu()

    def show_custom_question_input(self):
        """Affiche l'interface pour ajouter une question personnalisée"""
        self.layout.clear_widgets()

        # ScrollView pour les inputs
        scroll = ScrollView()
        content = GridLayout(cols=1, spacing=10, size_hint_y=None, padding=10)
        content.bind(minimum_height=content.setter('height'))

        # Titre
        title = Label(text="Ajouter une question personnalisée", font_size=20, size_hint_y=None, height=50, bold=True)
        content.add_widget(title)

        # Input pour la question
        lbl_q = Label(text="Question :", font_size=16, size_hint_y=None, height=40)
        content.add_widget(lbl_q)
        self.question_input = TextInput(multiline=True, size_hint_y=None, height=80)
        content.add_widget(self.question_input)

        # Inputs pour les options
        self.inputs = []
        for i in range(4):
            lbl = Label(text=f"Option {i+1} :", font_size=14, size_hint_y=None, height=40)
            content.add_widget(lbl)
            opt_input = TextInput(multiline=False, size_hint_y=None, height=50)
            self.inputs.append(opt_input)
            content.add_widget(opt_input)

        # Input pour la bonne réponse
        lbl_c = Label(text="Bonne réponse (Option1, Option2, etc.) :", font_size=14, size_hint_y=None, height=40)
        content.add_widget(lbl_c)
        self.correct_input = TextInput(hint_text="Ex: Option1", multiline=False, size_hint_y=None, height=50)
        content.add_widget(self.correct_input)

        # Label pour les messages
        self.message_label = Label(text="", font_size=12, size_hint_y=None, height=40)
        content.add_widget(self.message_label)

        scroll.add_widget(content)
        self.layout.add_widget(scroll)

        # Boutons d'action
        btn_box = BoxLayout(size_hint_y=0.2, spacing=10)
        
        add_btn = Button(text="Ajouter question", font_size=16)
        add_btn.bind(on_press=self.add_custom_question)
        btn_box.add_widget(add_btn)

        start_btn = Button(text="Lancer quiz", font_size=16)
        start_btn.bind(on_press=self.start_custom_quiz)
        btn_box.add_widget(start_btn)

        back_btn = Button(text="Retour", font_size=16)
        back_btn.bind(on_press=lambda x: self.show_menu())
        btn_box.add_widget(back_btn)

        self.layout.add_widget(btn_box)

    def add_custom_question(self, instance):
        """Ajoute une question personnalisée"""
        question_text = self.question_input.text.strip()
        options = [inp.text.strip() for inp in self.inputs]
        correct = self.correct_input.text.strip()

        if not question_text:
            self.message_label.text = "Erreur : Question vide !"
            self.message_label.color = (1, 0, 0, 1)
            return

        if not all(options):
            self.message_label.text = "Erreur : Toutes les options doivent être remplies !"
            self.message_label.color = (1, 0, 0, 1)
            return

        if not correct:
            self.message_label.text = "Erreur : Bonne réponse vide !"
            self.message_label.color = (1, 0, 0, 1)
            return

        if correct not in options:
            self.message_label.text = "Erreur : La bonne réponse doit être une des options !"
            self.message_label.color = (1, 0, 0, 1)
            return

        new_question = {
            "question": question_text,
            "option": options,
            "correct_answer": correct
        }
        self.custom_questions.append(new_question)

        # Réinitialiser les champs
        self.question_input.text = ""
        for inp in self.inputs:
            inp.text = ""
        self.correct_input.text = ""

        self.message_label.text = f"✓ Question ajoutée ! ({len(self.custom_questions)} questions)"
        self.message_label.color = (0, 1, 0, 1)

    def start_custom_quiz(self, instance):
        """Lance le quiz avec les questions personnalisées"""
        if len(self.custom_questions) == 0:
            self.message_label.text = "Erreur : Ajoutez au moins une question !"
            self.message_label.color = (1, 0, 0, 1)
            return

        # Initialiser les questions et les mélanger
        self.questions = self.custom_questions.copy()
        random.shuffle(self.questions)
        self.current_question = 0
        self.score = 0
        self.theme = "personnalisé"
        self.show_question()

    def show_question(self):
        self.layout.clear_widgets()
        
        if self.current_question >= len(self.questions):
            self.show_result()
            return

        q = self.questions[self.current_question]

        # Barre de progression
        progress = Label(
            text=f"Question {self.current_question + 1}/{len(self.questions)}", 
            font_size=14, 
            size_hint_y=0.08
        )
        self.layout.add_widget(progress)

        # Question
        self.question_label = Label(
            text=q["question"], 
            font_size=20, 
            size_hint_y=0.15
        )
        self.layout.add_widget(self.question_label)

        # Options (mélangées aussi)
        self.option_buttons = []
        options = q["option"].copy()
        random.shuffle(options)
        
        for option in options:
            btn = Button(text=option, font_size=16, size_hint_y=0.15)
            btn.bind(on_press=self.select_option)
            self.option_buttons.append(btn)
            self.layout.add_widget(btn)

        # Feedback
        self.feedback_label = Label(text="", font_size=16, size_hint_y=0.08)
        self.layout.add_widget(self.feedback_label)

        # Bouton Suivant
        self.next_button = Button(text="Suivant", size_hint_y=0.08, font_size=16)
        self.next_button.bind(on_press=self.next_question)
        self.next_button.disabled = True
        self.layout.add_widget(self.next_button)

    def select_option(self, instance):
        self.selected_option = instance.text
        correct_answer = self.questions[self.current_question]["correct_answer"]

        for btn in self.option_buttons:
            btn.disabled = True

        if self.selected_option == correct_answer:
            self.feedback_label.text = "✓ Bonne réponse !"
            self.feedback_label.color = (0, 1, 0, 1)
            self.score += 1
        else:
            self.feedback_label.text = f"✗ Mauvaise réponse ! (Bonne : {correct_answer})"
            self.feedback_label.color = (1, 0, 0, 1)

        self.next_button.disabled = False

    def next_question(self, instance):
        self.current_question += 1
        self.show_question()

    def show_result(self):
        self.layout.clear_widgets()
        percentage = (self.score / len(self.questions)) * 100
        result_text = f"Quiz terminé !\n\nScore: {self.score}/{len(self.questions)}\n({percentage:.1f}%)"
        
        result_label = Label(text=result_text, font_size=28, bold=True, size_hint_y=0.6)
        self.layout.add_widget(result_label)

        # Boutons
        btn_box = BoxLayout(size_hint_y=0.4, spacing=10)
        
        restart_btn = Button(text="Recommencer", font_size=18)
        restart_btn.bind(on_press=lambda x: self.show_theme_selection(None) if self.theme != "personnalisé" else self.show_custom_question_input())
        btn_box.add_widget(restart_btn)

        menu_btn = Button(text="Menu", font_size=18)
        menu_btn.bind(on_press=lambda x: self.show_menu())
        btn_box.add_widget(menu_btn)

        self.layout.add_widget(btn_box)

    def quit_app(self, instance):
        """Quitter l'application"""
        App.get_running_app().stop()


if __name__ == '__main__':
    ObjectiveQuiz().run()
