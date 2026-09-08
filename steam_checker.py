import requests


class PriceChecker:
    def __init__(self, appid):

        self.game = appid
        self.url = "https://store.steampowered.com/api/appdetails"

        self.params = {
            "appids": appid,
            "cc": "ph"
        }

    def getPrice(self):

        response = requests.get(self.url, params=self.params)
        data = response.json()

        game_data = data[str(self.game)]["data"]

        # Steam provides the image URL directly
        image_url = game_data.get("header_image")

        if "price_overview" in game_data:

            price_data = game_data["price_overview"]

            if price_data["discount_percent"] > 0:

                return (
                    game_data["name"],
                    price_data["initial_formatted"],
                    price_data["final_formatted"],
                    price_data["discount_percent"],
                    image_url
                )

            else:

                return (
                    game_data["name"],
                    price_data["final_formatted"],
                    price_data["final_formatted"],
                    price_data["discount_percent"],
                    image_url
                )

        else:

            return (
                game_data["name"],
                None,
                None,
                None,
                image_url
            )