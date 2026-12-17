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


def ask_integer(message, minimum, maximum):

    while True:
        try:
            value = int(input(message))

            if minimum <= value <= maximum:
                return value

            print(
                f"Introduce un numero entre "
                f"{minimum} y {maximum}."
            )

        except ValueError:
            print("Dato incorrecto. Introduce un numero entero.")


def ask_card(message, visible_cards):

    while True:
        try:
            code = input(message)
            card = parse_card(code)

            if card in visible_cards:
                print(
                    f"ERROR: La carta {card_code(card)} "
                    "ya fue ingresada."
                )
                print("Introduce otra carta.\n")
                continue

            visible_cards.append(card)
            return card

        except ValueError as error:
            print(f"ERROR: {error}")
            print("Intenta nuevamente.\n")


# ==========================================
# 2. CALCULO DE PUNTOS
# ==========================================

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


def next_card_probabilities(hand, deck):

    counts = Counter(
        rank for rank, suit in deck
    )

    print("\n--- PROBABILIDAD DE SIGUIENTE CARTA ---")

    total_cards = len(deck)
    bust_cards = 0

    for rank in RANKS:

        count = counts[rank]

        if count == 0:
            continue

        probability = count / total_cards * 100

        test_hand = hand + [(rank, "C")]

        if is_bust(test_hand):
            bust_cards += count

        print(
            f"{rank:>2}: {count:2} cartas | "
            f"{probability:6.2f}%"
        )

    print(
        f"\nCartas restantes: {total_cards}"
    )

    print(
        f"Probabilidad de pasarte: "
        f"{bust_cards / total_cards * 100:.2f}%"
    )


# ==========================================
# 4. ESTRATEGIA DE JUGADORES
# ==========================================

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
    action
):

    deck = available_cards.copy()
    random.shuffle(deck)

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


# ==========================================
# 8. ANALISIS DE DECISION
# ==========================================

def analyze_decisions(
    players,
    user_index,
    dealer_upcard,
    deck
):

    user_hand = players[user_index]

    total, soft = hand_value(user_hand)

    print("\n================================")
    print("       BLACKJACK PREDICTOR")
    print("================================")

    print(
        f"\nTu mano: "
        f"{[card_code(c) for c in user_hand]}"
    )

    print(f"Puntuacion: {total}")

    print(
        f"Mano suave: {'SI' if soft else 'NO'}"
    )

    print(
        f"Dealer visible: {card_code(dealer_upcard)}"
    )

    if is_blackjack(user_hand):
        print("\nTienes Blackjack natural.")
        return

    if is_bust(user_hand):
        print("\nTu mano ya supera 21.")
        return

    next_card_probabilities(user_hand, deck)

    print("\n--- EJECUTANDO SIMULACIONES ---")

    stand_results = monte_carlo(
        players, user_index,
        dealer_upcard, deck, "STAND"
    )

    hit_results = monte_carlo(
        players, user_index,
        dealer_upcard, deck, "HIT"
    )

    print(
        f"\nSimulaciones por accion: {SIMULATIONS}"
    )

    for name, results in [
        ("PLANTARSE", stand_results),
        ("PEDIR CARTA", hit_results)
    ]:

        print(f"\n--- {name} ---")

        for result in ("WIN", "LOSS", "PUSH"):
            print(
                f"{result}: {results[result]:.2f}%"
            )

        effective = (
            results["WIN"] +
            results["PUSH"] * 0.5
        )

        print(
            f"Indice favorable: {effective:.2f}%"
        )

    stand_score = (
        stand_results["WIN"] +
        stand_results["PUSH"] * 0.5
    )

    hit_score = (
        hit_results["WIN"] +
        hit_results["PUSH"] * 0.5
    )

    difference = abs(hit_score - stand_score)

    print("\n--- RECOMENDACION ---")

    if difference < 1:
        print("DECISION MUY CERRADA.")

    elif hit_score > stand_score:
        print("PEDIR CARTA presenta mejores resultados.")

    else:
        print("PLANTARSE presenta mejores resultados.")

    print(
        f"Diferencia estimada: {difference:.2f} "
        "puntos porcentuales"
    )


# ==========================================
# 9. INTERFAZ DE CONSOLA
# ==========================================

def main():

    print("\n================================")
    print("       BLACKJACK PREDICTOR 1.1")
    print("================================")

    visible_cards = []

    # Numero de jugadores.
    number_players = ask_integer(
        "\nNumero de jugadores (incluyendote): ",
        1, 7
    )

    players = []

    # Tus dos cartas.
    print("\n--- TUS CARTAS ---")

    user_hand = []

    for i in range(2):

        card = ask_card(
            f"Introduce tu carta {i + 1}: ",
            visible_cards
        )

        user_hand.append(card)

    players.append(user_hand)

    # Una carta visible por cada otro jugador.
    for index in range(1, number_players):

        print(f"\n--- JUGADOR {index + 1} ---")

        card = ask_card(
            f"Introduce la carta visible del jugador "
            f"{index + 1}: ",
            visible_cards
        )

        players.append([card])

    # Carta visible del dealer.
    print("\n--- DEALER ---")

    dealer_upcard = ask_card(
        "Introduce la carta visible del dealer: ",
        visible_cards
    )

    # Crear baraja con todas las cartas conocidas retiradas.
    deck = remaining_deck(visible_cards)

    print("\n================================")
    print("       ESTADO DE LA MESA")
    print("================================")

    for index, hand in enumerate(players):

        if index == 0:
            label = "TU MANO"
            points = hand_value(hand)[0]
        else:
            label = f"JUGADOR {index + 1}"
            points = "Desconocido"

        print(
            f"{label}: "
            f"{[card_code(c) for c in hand]} "
            f"| Puntos: {points}"
        )

    print(
        f"\nDealer: {card_code(dealer_upcard)}"
    )

    print(f"Cartas conocidas: {len(visible_cards)}")
    print(f"Cartas restantes: {len(deck)}")

    # Ejecutar analisis.
    analyze_decisions(
        players,
        0,
        dealer_upcard,
        deck
    )


# ==========================================
# 10. INICIO DEL PROGRAMA
# ==========================================

if __name__ == "__main__":

    while True:

        try:
            main()
            break

        except KeyboardInterrupt:
            print("\nPrograma cancelado.")
            break