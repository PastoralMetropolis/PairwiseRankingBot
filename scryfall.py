import requests
import time


def fetch_cards(url):
    output_cards = []
    page = requests.get(url).json()
    for card in page["data"]:
        if "image_uris" in card.keys():
            output_cards.append(card)
        else:
            print(card)
    while page["has_more"]:
        time.sleep(0.5)
        page = requests.get(page["next_page"]).json()
        for card in page["data"]:
            if "image_uris" in card.keys():
                output_cards.append(card)
            else:
                print(card)
    return output_cards
