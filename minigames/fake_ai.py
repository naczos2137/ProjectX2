from typing import Any
import random
from minigames.minigame import MiniGame
from player import Player
import time
import requests
from typing import Callable
import threading

AI_TIMEOUT = 40

class FakeAi(MiniGame):
    last_ai_request_time = 0

    def __init__(self, players: dict[str, Player]):
        self.players: dict[str, Player] = players
        self.ai_detector_id: str = random.choice(list(players.keys()))
        self.question: str = ""
        self.answers_dict: dict[str, str] = {}
        self.answers_list: list[list[str | str]] = []
        self.chosen_answer_autor: str | None = None

        self.finished = False

    def get_state(self, player_id: str):

        game_state = {
            "ai_detector_id": self.ai_detector_id,
            "question": self.question,
            "answers": self.answers_list,
            "chosen_answer_autor": self.chosen_answer_autor,
        }
        return game_state

    def set_info(self, player_id: str, info: dict[str, Any]):
        if not self.finished:
            if "set_question" in info:
                self.question = info["set_question"]
                threading.Thread(target=self.get_ai_text, daemon=True).start()
            if "set_answers" in info:
                self.answers_dict[player_id] = info["set_answers"]
                if len(self.answers_dict) == len(self.players):
                    self.answers_list = list(self.answers_dict.items())
                    random.shuffle(self.answers_list)
            if "chosen_answer" in info:
                self.finished = True
                self.chosen_answer_autor = info["chosen_answer"]
                if self.chosen_answer_autor == "ai":
                    self.players[self.ai_detector_id].money += 500
                    for player in self.players.values():
                        if player.player_id == self.ai_detector_id:
                            continue
                        player.new_beers += 1
                else:
                    self.players[self.ai_detector_id].new_beers += 1
                    self.players[self.chosen_answer_autor].money += 500


    def get_ai_text(self) -> str:
        if time.time() - self.last_ai_request_time < AI_TIMEOUT:
            time.sleep(AI_TIMEOUT - (time.time() - self.last_ai_request_time))
        self.last_ai_request_time = time.time()

        response = requests.post(
            "http://IP_TWOJEGO_VPS:11434/api/generate",
            json={
                "model": "bielik",
                "prompt": self.question,
                "stream": False
            }
        )

        print(response.json()["message"]["content"])

        self.answers_dict["ai"] = response.json()["message"]["content"]

        if len(self.answers_dict) == len(self.players):
            self.answers_list = list(self.answers_dict.items())
            random.shuffle(self.answers_list)

