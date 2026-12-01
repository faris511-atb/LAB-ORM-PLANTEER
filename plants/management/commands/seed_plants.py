"""Add the 7 sample plants with their photos and the countries they are native to:  python manage.py seed_plants

The photos and flags are inside the project (plants/seed_images/), so no internet is needed.
The flags are from https://flagicons.lipis.dev/ (saved as PNG).
Plants that already exist (same name) are not added again, but their countries are set.
Add --reset to delete all the plants first:  python manage.py seed_plants --reset
"""

from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from plants.models import Country, Plant

IMAGES = Path(__file__).resolve().parents[2] / "seed_images"

# Country name -> flag file in seed_images/flags/
COUNTRIES = {
    "Saudi Arabia": "sa.png", "Iraq": "iq.png", "Kuwait": "kw.png", "United Arab Emirates": "ae.png",
    "Oman": "om.png", "Egypt": "eg.png", "Sudan": "sd.png", "Mexico": "mx.png", "Guatemala": "gt.png",
    "Turkey": "tr.png", "Iran": "ir.png", "Greece": "gr.png", "Italy": "it.png", "Spain": "es.png", "Syria": "sy.png",
}

# Added in this order, so the newest three (shown first on the home page) are Pear, Watermelon and Beetroot
PLANTS = [
    {
        "name": "Date Palm", "image": "date-palm.jpg", "category": "tree", "is_edible": True,
        "about": "A desert palm that lives for many years and handles heat and drought. It has been grown in Arabia for thousands of years.",
        "used_for": "Dates are eaten fresh or dried, the leaves are woven into mats and baskets, and the trunk is used in building.",
        "countries": ["Saudi Arabia", "Iraq", "Kuwait", "United Arab Emirates", "Oman", "Egypt"],
    },
    {
        "name": "Echeveria", "image": "echeveria.jpg", "category": "succulent", "is_edible": False,
        "about": "A small succulent whose thick leaves grow in the shape of a rose. It needs sun and very little water.",
        "used_for": "Grown in small pots to decorate homes, offices and balconies.",
        "countries": ["Mexico", "Guatemala"],
    },
    {
        "name": "Mint", "image": "mint.jpg", "category": "herb", "is_edible": True,
        "about": "A fragrant herb with fresh-smelling green leaves. It grows fast in pots and wet places.",
        "used_for": "Added to tea and drinks, and used in salads, cooking and desserts.",
        "countries": ["Turkey", "Iran", "Greece"],
    },
    {
        "name": "Olive", "image": "olive.jpg", "category": "tree", "is_edible": True,
        "about": "An evergreen tree from the Mediterranean that can live for hundreds of years and handles drought.",
        "used_for": "Olives are eaten after curing, olive oil is pressed from them, and the wood is used for carving.",
        "countries": ["Greece", "Italy", "Spain", "Turkey", "Syria"],
    },
    {
        "name": "Beetroot", "image": "beetroot.jpg", "category": "vegetables", "is_edible": True,
        "about": "A root vegetable with a deep red color and a sweet taste. Its leaves can be eaten too.",
        "used_for": "Used in salads, juices and soups, and as a natural red food color.",
        "countries": ["Italy", "Greece", "Spain"],
    },
    {
        "name": "Watermelon", "image": "watermelon.jpg", "category": "fruit", "is_edible": True,
        "about": "A trailing plant with big fruits: green outside, red, sweet and full of water inside.",
        "used_for": "Eaten fresh in summer, and used in juices and fruit salads.",
        "countries": ["Sudan", "Egypt"],
    },
    {
        "name": "Pear", "image": "pear.jpg", "category": "fruit", "is_edible": True,
        "about": "A fruit tree with sweet, juicy fruits that are wide at the bottom and narrow at the top.",
        "used_for": "Eaten fresh, baked in desserts, and made into juice and jam.",
        "countries": ["Turkey", "Iran", "Greece"],
    },
]


class Command(BaseCommand):
    help = "Add the 7 sample plants with their photos and countries"

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Delete all the plants before adding")

    def handle(self, *args, **options):
        if options["reset"]:
            for plant in Plant.objects.all():
                plant.image.delete(save=False)
            Plant.objects.all().delete()
            self.stdout.write("All plants deleted.")

        countries = self.add_countries()

        added = 0
        for item in PLANTS:
            plant = Plant.objects.filter(name=item["name"]).first()
            if plant:
                plant.countries.set([countries[name] for name in item["countries"]])
                self.stdout.write(f"- {item['name']}: already added, its countries are set")
                continue
            plant = Plant(
                name=item["name"], about=item["about"], used_for=item["used_for"],
                category=item["category"], is_edible=item["is_edible"],
            )
            with open(IMAGES / item["image"], "rb") as photo:
                plant.image.save(item["image"], File(photo), save=False)   # copied to media/images/
            plant.save()
            # ManyToMany: .set() links the plant to its countries (after the plant is saved and has an id)
            plant.countries.set([countries[name] for name in item["countries"]])
            added += 1
            self.stdout.write(self.style.SUCCESS(f"+ {item['name']}"))

        self.stdout.write(self.style.SUCCESS(f"Done: {added} plants added."))

    def add_countries(self) -> dict:
        """Add the countries with their flags (once), and return {name: country}."""
        countries = {}
        for name, flag in COUNTRIES.items():
            country = Country.objects.filter(name=name).first()
            if country is None:
                country = Country(name=name)
                with open(IMAGES / "flags" / flag, "rb") as image:
                    country.flag.save(flag, File(image), save=False)      # copied to media/flags/
                country.save()
            countries[name] = country
        self.stdout.write(f"Countries: {len(countries)}")
        return countries
