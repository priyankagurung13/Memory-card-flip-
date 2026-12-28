import random
from http.server import BaseHTTPRequestHandler, HTTPServer

SYMBOLS = ["🍎", "🍌", "🍇", "🍓", "🍒", "🥝", "🍍", "🍑", "🍋", "🥭"]
LEVELS = {"Easy": 0.4, "Medium": 0.7, "Hard": 1.0}

cards, matched, open_cards, ai_memory = [], [], [], {}
player_score = ai_score = 0
turn, level_name = "player", "Medium"
message = "Your turn. Flip two cards."

def ai_see_card(position):
    # Easy remembers 40%, Medium 70%, Hard 100% of revealed cards.
    if position not in matched and random.random() < LEVELS[level_name]:
        ai_memory[position] = cards[position]


def find_known_pair():
    seen = {}
    for position, symbol in ai_memory.items():
        if position in matched:
            continue
        if symbol in seen:
            return seen[symbol], position
        seen[symbol] = position
    return None


def unknown_cards(exclude=None):
    choices = []
    for i in range(20):
        if i not in matched and i not in ai_memory and i != exclude:
            choices.append(i)
    return choices


def random_card(exclude=None):
    choices = unknown_cards(exclude)
    if not choices:
        choices = [i for i in range(20) if i not in matched and i != exclude]
    return random.choice(choices)


def ai_choose_first():
    pair = find_known_pair()
    return pair[0] if pair else random_card()


def ai_choose_second(first):
    for position, symbol in ai_memory.items():
        if position != first and position not in matched and symbol == cards[first]:
            return position
    return random_card(first)


# GAME RULES

def new_game(level="Medium"):
    global cards, matched, open_cards, ai_memory
    global player_score, ai_score, turn, level_name, message
    level_name = level if level in LEVELS else "Medium"
    cards = SYMBOLS * 2
    random.shuffle(cards)
    matched, open_cards, ai_memory = [], [], {}
    player_score = ai_score = 0
    turn, message = "player", "Your turn. Flip two cards."


def open_card(position):
    open_cards.append(position)
    ai_see_card(position)


def player_click(position):
    global message
    if turn != "player" or position in matched or position in open_cards:
        return
    if len(open_cards) < 2:
        open_card(position)
        message = "Flip one more card." if len(open_cards) == 1 else "Checking pair..."


def ai_step():
    if turn == "ai" and len(matched) < 20:
        if len(open_cards) == 0:
            open_card(ai_choose_first())
        elif len(open_cards) == 1:
            open_card(ai_choose_second(open_cards[0]))


def check_pair():
    global matched, player_score, ai_score, turn, message
    if len(open_cards) != 2:
        return
    first, second = open_cards
    open_cards.clear()

    if cards[first] == cards[second]:
        matched += [first, second]
        ai_memory.pop(first, None)
        ai_memory.pop(second, None)
        if turn == "player":
            player_score += 1
        else:
            ai_score += 1
        if len(matched) == 20:
            message = ("Game over. You win!" if player_score > ai_score else
                       "Game over. AI wins!" if ai_score > player_score else
                       "Game over. It is a draw!")
        elif turn == "ai":
            message = "AI matched a pair. AI plays again."
        else:
            message = "You matched a pair. Play again."
    else:
        turn = "ai" if turn == "player" else "player"
        message = "No match. AI turn." if turn == "ai" else "No match. Your turn."


# HTML CONNECTION:

def next_step():
    # HTML refresh moves checking/AI steps forward without JavaScript.
    if len(open_cards) == 2:
        return '<meta http-equiv="refresh" content="1;url=/check">'
    if turn == "ai" and len(matched) < 20:
        return '<meta http-equiv="refresh" content="1;url=/ai-step">'
    return ""


def board_html():
    buttons = []
    for i in range(20):
        if i in matched:
            state, shown = "matched", cards[i]
        elif i in open_cards:
            state, shown = "open", cards[i]
        else:
            state, shown = "hidden", "<span>?</span>"
        buttons.append('<form method="post" action="/click">'
                       '<button class="card ' + state + ' colour' + str(i % 3) +
                       '" name="position" value="' + str(i) + '">' + shown +
                       '</button></form>')
    return "".join(buttons)


def level_html():
    options = ""
    for level in LEVELS:
        selected = " selected" if level == level_name else ""
        options += '<option' + selected + '>' + level + '</option>'
    return options


def page_html():
    with open("index.html", encoding="utf-8") as file:
        page = file.read()
    return (page.replace("{{next_step}}", next_step())
                .replace("{{you_score}}", str(player_score).zfill(2))
                .replace("{{ai_score}}", str(ai_score).zfill(2))
                .replace("{{levels}}", level_html())
                .replace("{{you_active}}", " active" if turn == "player" else "")
                .replace("{{ai_active}}", " active" if turn == "ai" else "")
                .replace("{{board}}", board_html())
                .replace("{{message}}", message))


# sends HTML/CSS and receives form clicks

class Handler(BaseHTTPRequestHandler):
    def send_page(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page_html().encode())

    def do_GET(self):
        if self.path == "/":
            self.send_page()
        elif self.path == "/style.css":
            with open("style.css", "rb") as file:
                data = file.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/css; charset=utf-8")
            self.end_headers()
            self.wfile.write(data)
        elif self.path == "/check":
            check_pair()
            self.send_page()
        elif self.path == "/ai-step":
            ai_step()
            self.send_page()
        else:
            self.send_error(404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        value = self.rfile.read(length).decode().split("=")[1]  # position=3
        if self.path == "/click":
            player_click(int(value))
        elif self.path == "/new":
            new_game(value)
        else:
            self.send_error(404)
            return
        self.send_page()

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    new_game()
    print("Open http://localhost:8000")
    HTTPServer(("localhost", 8000), Handler).serve_forever()