
def normalize_id(component_id):

    component_id = str(component_id).upper()

    component_id = component_id.strip()

    component_id = component_id.replace(
        "_", "-"
    )

    component_id = component_id.replace(
        " ", ""
    )

    return component_id


def compare_ids(id1, id2):

    normalized_1 = normalize_id(id1)

    normalized_2 = normalize_id(id2)

    if normalized_1 == normalized_2:

        return "Exact normalized match"

    return "Needs further verification"


if __name__ == "__main__":

    print(
        compare_ids("PS-04A", "PS04A")
    )

    print(
        compare_ids("PS-04", "PS-40")
    )
