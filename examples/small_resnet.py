"""A residual network small enough to write out in full, and its structure found again."""

from polymer import ResNet, count, parse, unroll


def small_resnet():
    return ResNet(image=(3, 8), channels=(2, 4), blocks=(1, 1), classes=5, stem=(3, 1, 1), pool=(2, 2, 0))


if __name__ == "__main__":
    network = small_resnet()
    print(network)
    print(f"\n{count(network)}")

    flat = unroll(network)
    parsed = parse(flat)
    print(f"\n{flat}")
    print(f"found {len(parsed.vertices)} vertices and {len(parsed.cables)} cables")
    print(f"unrolls to the same graph: {unroll(parsed) == flat}")
