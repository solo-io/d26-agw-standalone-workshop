"""D26 channel lookup used by the care assistant."""

CHANNELS = {
    "ESPN": 31,
    "Sports Plus": 44,
    "CNN": 12,
    "HBO": 300,
}


def channel_number(name):
    return CHANNELS[name]
