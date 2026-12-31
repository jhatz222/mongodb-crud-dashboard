"""Insert/update the synthetic demonstration dataset without clearing a database."""
import os

from crud import AnimalShelter
from dashboard_data import load_sample_data


def main():
    shelter = AnimalShelter(
        db=os.environ.get("MONGODB_DATABASE", "animal_shelter"),
        collection=os.environ.get("MONGODB_COLLECTION", "outcomes"),
    )
    try:
        for record in load_sample_data():
            shelter.collection.update_one({"animal_id": record["animal_id"]},
                                          {"$set": record}, upsert=True)
        print("Synthetic sample records seeded.")
    finally:
        shelter.close()


if __name__ == "__main__":
    main()
