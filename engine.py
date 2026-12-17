import random
from collections import Counter

# ==========================================
# BLACKJACK PREDICTOR 1.1
# Motor probabilistico de Blackjack
# ==========================================

SUITS = {
    "C": "Corazones",
    "P": "Picas",
    "T": "Treboles",
    "D": "Diamantes"
}

RANKS = [
    "A", "2", "3", "4", "5", "6", "7",
    "8", "9", "10", "J", "Q", "K"
]

SIMULATIONS = 20000


# ==========================================
# 1. GENERACION Y VALIDACION DE CARTAS
# ==========================================

def create_deck():
    return [(rank, suit) for rank in RANKS for suit in SUITS]


def card_code(card):
    rank, suit = card
    return f"{rank}{suit}"


def parse_card(code):
    code = code.strip().upper().replace("-", "")

    if len(code) < 2:
        raise ValueError("Formato incorrecto.")

    suit = code[-1]
    rank = code[:-1]

    if suit not in SUITS or rank not in RANKS:
        raise ValueError(
            "Carta invalida. Ejemplo: 10C, AP, 7D."
        )

    return rank, suit


def card_value(rank):

    if rank == "A":
        return 11

    if rank in ("J", "Q", "K"):
        return 10

    return int(rank)


def hand_value(hand):

    total = sum(
        card_value(rank)
        for rank, suit in hand
    )

    aces = sum(
        1 for rank, suit in hand
        if rank == "A"
    )

    while total > 21 and aces:
        total -= 10
        aces -= 1

    soft = aces > 0

    return total, soft


def is_blackjack(hand):

    return len(hand) == 2 and hand_value(hand)[0] == 21


def is_bust(hand):

    return hand_value(hand)[0] > 21


# ==========================================
# 3. DISTRIBUCION DE CARTAS RESTANTES
# ==========================================

def remaining_deck(visible_cards):

    deck = create_deck()

    for card in visible_cards:

        if card not in deck:
            raise ValueError(
                f"Carta inexistente: {card_code(card)}"
            )

        deck.remove(card)

    return deck


def play_opponent(hand, deck):

    # Estrategia simplificada:
    # Pedir mientras tenga menos de 17.

    while hand_value(hand)[0] < 17:

        if not deck:
            break

        hand.append(deck.pop())

    return hand


def play_user(hand, deck, action):

    if action == "HIT" and not is_bust(hand):

        if deck:
            hand.append(deck.pop())

        return play_opponent(hand, deck)

    return hand


# ==========================================
# 5. TURNO DEL DEALER
# ==========================================

def play_dealer(hand, deck):

    # Regla H17:
    # El dealer pide con 16 o menos
    # y tambien con 17 suave.

    while True:

        total, soft = hand_value(hand)

        if total < 17 or (total == 17 and soft):

            if not deck:
                break

            hand.append(deck.pop())

        else:
            break

    return hand


# ==========================================
# 6. COMPARACION DE RESULTADOS
# ==========================================

def determine_result(player, dealer):

    if is_bust(player):
        return "LOSS"

    if is_blackjack(dealer):

        if is_blackjack(player):
            return "PUSH"

        return "LOSS"

    if is_blackjack(player):
        return "WIN"

    if is_bust(dealer):
        return "WIN"

    player_total = hand_value(player)[0]
    dealer_total = hand_value(dealer)[0]

    if player_total > dealer_total:
        return "WIN"

    if player_total < dealer_total:
        return "LOSS"

    return "PUSH"


# ==========================================
# 7. SIMULACION MONTE CARLO
# ==========================================

def simulate_round(
    original_players,
    user_index,
    dealer_upcard,
    available_cards,
    action,
    rng=None
):

    deck = available_cards.copy()
    (rng or random).shuffle(deck)

    players = [
        hand.copy() for hand in original_players
    ]

    # Comprobar cartas necesarias:
    # Una carta oculta del dealer y una
    # segunda carta para cada jugador rival.

    required_cards = len(players)

    if len(deck) < required_cards:
        return None

    # Carta oculta del dealer.
    dealer = [dealer_upcard, deck.pop()]

    # Completar las manos de los otros jugadores.
    for index, hand in enumerate(players):

        if index != user_index:
            hand.append(deck.pop())

    if is_blackjack(dealer):
        return determine_result(players[user_index], dealer)

    # Turno de todos los jugadores.
    for index, hand in enumerate(players):

        if index == user_index:
            play_user(hand, deck, action)

        else:
            play_opponent(hand, deck)

    # Turno del dealer.
    if not is_blackjack(dealer):

        if any(not is_bust(hand) for hand in players):
            play_dealer(dealer, deck)

    return determine_result(
        players[user_index],
        dealer
    )


def monte_carlo(
    players,
    user_index,
    dealer_upcard,
    available_cards,
    action,
    simulations=SIMULATIONS
):

    results = Counter()

    for _ in range(simulations):

        result = simulate_round(
            players,
            user_index,
            dealer_upcard,
            available_cards,
            action
        )

        if result:
            results[result] += 1

    total = sum(results.values())

    if total == 0:
        raise ValueError(
            "No fue posible realizar las simulaciones."
        )

    return {
        "WIN": results["WIN"] / total * 100,
        "LOSS": results["LOSS"] / total * 100,
        "PUSH": results["PUSH"] / total * 100
    }



def analyze(payload):
    """Run a fictional, reproducible experiment. No wagers or money."""
    if not isinstance(payload, dict):
        raise ValueError("Configuración inválida.")
    raw_players = payload.get("players")
    if not isinstance(raw_players, list) or not 1 <= len(raw_players) <= 7:
        raise ValueError("Selecciona entre uno y siete jugadores.")
    if any(not isinstance(h, list) or len(h) != (2 if i == 0 else 1)
           for i, h in enumerate(raw_players)):
        raise ValueError("Completa las dos cartas propias y una por rival.")
    try:
        players = [[parse_card(c) for c in h] for h in raw_players]
        dealer = parse_card(payload["dealer"])
    except (KeyError, TypeError, AttributeError):
        raise ValueError("Completa las cartas visibles.") from None
    visible = [c for h in players for c in h] + [dealer]
    deck = remaining_deck(visible)
    n = payload.get("simulations", 20000)
    if type(n) is not int or n not in (1000, 5000, 10000, 20000):
        raise ValueError("Cantidad de simulaciones no válida.")
    hand = players[0]
    total, soft = hand_value(hand)
    counts = Counter(r for r, s in deck)
    rows = []
    for rank in RANKS:
        count = counts[rank]
        value = hand_value(hand + [(rank, "C")])[0]
        rows.append(dict(rank=rank, count=count, probability=count / len(deck) * 100,
                         points=value, bust=value > 21))
    risk = sum(r["count"] for r in rows if r["bust"]) / len(deck) * 100
    outcomes = {}
    for action in ("STAND", "HIT"):
        if action == "HIT" and (is_blackjack(hand) or is_bust(hand)):
            continue
        rng = random.Random(21)
        results = Counter(simulate_round(players, 0, dealer, deck, action, rng)
                          for _ in range(n))
        if None in results:
            raise ValueError("No quedan cartas suficientes.")
        outcomes[action] = {k: results[k] / n * 100 for k in ("WIN", "LOSS", "PUSH")}
    return dict(total=total, soft=soft, natural=is_blackjack(hand), remaining=len(deck),
                simulations=n, risk=risk, ranks=rows, outcomes=outcomes)
