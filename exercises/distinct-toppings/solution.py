# Time O(choices * log(choices) * portions), space O(portions) besides the result.
def distinct_toppings(portions, most):
    portions = sorted(portions)
    choices = []
    choice = []

    def choose(start):
        if choice:
            choices.append(choice[:])
        if len(choice) == most:
            return
        for position in range(start, len(portions)):
            # The same topping in the same place would give the same choices again.
            if position > start and portions[position] == portions[position - 1]:
                continue
            choice.append(portions[position])
            choose(position + 1)
            choice.pop()

    choose(0)
    return sorted(choices, key=lambda choice: (len(choice), choice))
