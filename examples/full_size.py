"""AlexNet and ResNet-18 at full size."""

from polymer import AlexNet, ResNet, count


def resnet18():
    return ResNet(image=(3, 224), channels=(64, 128, 256, 512), blocks=(2, 2, 2, 2), classes=1000)


if __name__ == "__main__":
    print(AlexNet())
    for network in AlexNet(), resnet18():
        sizes = count(network)
        print(f"\n{network.name}")
        for name, size in sizes.items():
            print(f"  {name:8} {size:>13,}")
