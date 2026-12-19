# Time O(layouts * boxes^2), space O(boxes^2) besides the result.
def nested_box_layouts(boxes, depth):
    layouts = []

    def draw(layout, unopened, level):
        if unopened == 0 and level == 0:
            layouts.append(layout)
            return
        # Opening first gives the layouts in sorted order.
        if unopened > 0 and level < depth:
            draw(layout + "[", unopened - 1, level + 1)
        if level > 0:
            draw(layout + "]", unopened, level - 1)

    draw("", boxes, 0)
    return layouts
