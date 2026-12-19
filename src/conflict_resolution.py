
def compare_facts(fact1, fact2):

    if fact1["value"] == fact2["value"]:

        return {
            "status": "No conflict"
        }

    if fact1["revision"] != fact2["revision"]:

        return {

            "status": "Version-scoped difference",

            "fact1": fact1,

            "fact2": fact2

        }

    return {

        "status": "Potential conflict",

        "fact1": fact1,

        "fact2": fact2,

        "requires_review": True

    }
