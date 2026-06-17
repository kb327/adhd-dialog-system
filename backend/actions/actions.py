from typing import Any, Text, Dict, List
import re

from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet


def extract_minutes(duration: str | None) -> int | None:
    if not duration:
        return None

    match = re.search(r"\d+", duration)
    if not match:
        return None

    return int(match.group())


class ActionStartFocusMode(Action):
    def name(self) -> Text:
        return "action_start_focus_mode"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any]
    ) -> List[Dict[Text, Any]]:

        duration = tracker.get_slot("duration")
        minutes = extract_minutes(duration)
        style = tracker.get_slot("response_style") or "nieformalny"

        if minutes is None:
            if style == "formalny":
                text = (
                    "Proszę podać czas trwania sesji skupienia. "
                    "Dostępne opcje to 5, 10, 15, 20, 25 albo 30 minut."
                )
            else:
                text = (
                    "Na ile minut ustawiamy skupienie? "
                    "Wybierz 5, 10, 15, 20, 25 albo 30 minut."
                )

            dispatcher.utter_message(text=text)
            return []

        if minutes not in [5, 10, 15, 20, 25, 30]:
            if style == "formalny":
                text = (
                    "Wybrany czas nie jest obsługiwany. "
                    "Proszę wybrać 5, 10, 15, 20, 25 albo 30 minut."
                )
            else:
                text = (
                    "Tego czasu nie obsługuję. "
                    "Wybierz 5, 10, 15, 20, 25 albo 30 minut."
                )

            dispatcher.utter_message(text=text)
            return []

        if style == "formalny":
            message = f"Tryb skupienia został uruchomiony na {minutes} minut."
        else:
            message = f"Super, startujemy. Masz {minutes} minut skupienia."

        dispatcher.utter_message(
            json_message={
                "type": "focus_started",
                "duration": minutes,
                "message": message
            }
        )

        dispatcher.utter_message(text=message)

        return [
            SlotSet("duration", f"{minutes} minut")
        ]


class ActionStopFocusMode(Action):
    def name(self) -> Text:
        return "action_stop_focus_mode"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any]
    ) -> List[Dict[Text, Any]]:

        style = tracker.get_slot("response_style") or "nieformalny"

        if style == "formalny":
            message = "Tryb skupienia został zatrzymany."
        else:
            message = "Okej, zatrzymuję skupienie."

        dispatcher.utter_message(
            json_message={
                "type": "focus_stopped",
                "message": message
            }
        )

        dispatcher.utter_message(text=message)

        return [
            SlotSet("duration", None)
        ]


class ActionSetResponseStyle(Action):
    def name(self) -> Text:
        return "action_set_response_style"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any]
    ) -> List[Dict[Text, Any]]:

        style = tracker.get_slot("response_style")

        if not style:
            dispatcher.utter_message(
                text="Wybierz styl odpowiedzi: formalny albo nieformalny."
            )
            return []

        style = style.lower()

        if style not in ["formalny", "nieformalny"]:
            dispatcher.utter_message(
                text="Dostępne style odpowiedzi to: formalny i nieformalny."
            )
            return []

        if style == "formalny":
            message = "Styl odpowiedzi został ustawiony na formalny."
        else:
            message = "Jasne, od teraz odpowiadam luźniej."

        dispatcher.utter_message(
            json_message={
                "type": "style_changed",
                "style": style,
                "message": message
            }
        )

        dispatcher.utter_message(text=message)

        return [
            SlotSet("response_style", style)
        ]


class ActionShowTasks(Action):
    def name(self) -> Text:
        return "action_show_tasks"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any]
    ) -> List[Dict[Text, Any]]:

        style = tracker.get_slot("response_style") or "nieformalny"

        if style == "formalny":
            message = "Lista zadań jest dostępna w panelu po lewej stronie."
        else:
            message = "Zadania znajdziesz po lewej stronie."

        dispatcher.utter_message(
            json_message={
                "type": "task_list"
            }
        )

        dispatcher.utter_message(text=message)

        return []