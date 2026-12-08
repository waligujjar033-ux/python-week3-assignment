from dataclasses import dataclass


class OutOfStockError(Exception):
    """Raised when the requested quantity exceeds available stock."""


class Product:
    """Represent a product in the catalog."""

    __slots__ = ("sku", "name", "_price", "_stock")

    created = 0

    def __init__(self, sku: str, name: str, price: int, stock: int) -> None:
        """Initialize a product with validated price and stock."""
        self.sku = sku
        self.name = name
        self.price = price
        self.stock = stock
        Product.created += 1

    @property
    def price(self) -> int:
        """Return the product price."""
        return self._price

    @price.setter
    def price(self, value: int) -> None:
        """Validate and update the product price."""
        if value <= 0:
            raise ValueError("price must be greater than zero")

        self._price = value

    @property
    def stock(self) -> int:
        """Return the available stock."""
        return self._stock

    @stock.setter
    def stock(self, value: int) -> None:
        """Validate and update the available stock."""
        if value < 0:
            raise ValueError("stock cannot be negative")

        self._stock = value


@dataclass
class CartItem:
    """Represent a product and its quantity in the cart."""

    product: Product
    quantity: int

    def line_total(self) -> int:
        """Calculate the total price of this cart item."""
        return self.product.price * self.quantity


class Cart:
    """Manage shopping cart items, discounts and checkout."""

    discount_codes = {
        "SAVE10": (10, 0, 0),
        "FLAT500": (0, 500, 5000),
    }

    def __init__(self) -> None:
        """Initialize an empty shopping cart."""
        self._items: dict[str, CartItem] = {}
        self._code: str | None = None

    def add(self, product: Product, qty: int = 1) -> None:
        """Add a product or increase its existing quantity."""
        if qty <= 0:
            raise ValueError("quantity must be greater than zero")

        existing = self._items.get(product.sku)
        current_qty = existing.quantity if existing else 0

        if existing is not None:
            product = existing.product

        if product.stock == 0:
            raise OutOfStockError(f"{product.name} is out of stock.")

        if current_qty + qty > product.stock:
            raise OutOfStockError(
                f"only {product.stock} {product.name} in stock "
                f"({current_qty} already in cart)."
            )

        if existing is not None:
            existing.quantity += qty
        else:
            self._items[product.sku] = CartItem(product, qty)

    def remove(self, sku: str, qty: int | None = None) -> None:
        """Remove a quantity or an entire cart item."""
        if qty is not None and qty <= 0:
            raise ValueError("quantity must be greater than zero")

        if sku not in self._items:
            return

        item = self._items[sku]

        if qty is None or qty >= item.quantity:
            del self._items[sku]
        else:
            item.quantity -= qty

    def subtotal(self) -> int:
        """Calculate the cart subtotal before discounts."""
        return sum(item.line_total() for item in self._items.values())

    def apply_code(self, code: str) -> None:
        """Apply a valid case-insensitive discount code."""
        code = code.upper()

        if code not in self.discount_codes:
            raise ValueError(f"unknown code '{code}'.")

        self._code = code

    def discount(self) -> int:
        """Calculate the discount for the applied code."""
        if self._code is None:
            return 0

        percentage, fixed, minimum = self.discount_codes[self._code]
        subtotal = self.subtotal()

        if subtotal < minimum:
            return 0

        amount = subtotal * percentage // 100 + fixed

        return min(amount, subtotal)

    def total(self) -> int:
        """Calculate the final total after discounts."""
        return self.subtotal() - self.discount()

    def receipt(self) -> str:
        """Return a formatted shopping receipt."""
        lines = ["Receipt"]

        for item in self._items.values():
            lines.append(
                f"  {item.product.name:<20}"
                f"{item.quantity:>3} x Rs "
                f"{item.product.price:>5,}   "
                f"Rs {item.line_total():>6,}"
            )

        lines.append(f"  {'Subtotal':<37}Rs {self.subtotal():>6,}")

        if self._code is not None:
            label = f"Discount ({self._code})"
            lines.append(f"  {label:<37}Rs {-self.discount():>6,}")

        lines.append(f"  {'Total':<37}Rs {self.total():>6,}")

        return "\n".join(lines)

    def checkout(self) -> int:
        """Validate stock, complete checkout and empty the cart."""
        for item in self._items.values():
            if item.quantity > item.product.stock:
                raise OutOfStockError(f"not enough {item.product.name} in stock.")

        final_total = self.total()

        for item in self._items.values():
            item.product.stock -= item.quantity

        self._items.clear()
        self._code = None

        return final_total

    def is_empty(self) -> bool:
        """Return whether the cart is empty."""
        return not self._items

    def get_item(self, sku: str) -> CartItem:
        """Return a cart item by its product SKU."""
        return self._items[sku]


def main() -> None:
    """Demonstrate shopping cart operations."""
    notebook = Product("P01", "Notebook A5", 350, 50)
    pen = Product("P02", "Gel Pen (pack of 5)", 400, 30)
    backpack = Product("P03", "Backpack", 4500, 3)
    Product("P04", "Water Bottle", 1200, 10)
    lamp = Product("P05", "Desk Lamp", 3200, 0)

    cart = Cart()

    print(f"Products created: {Product.created}")

    cart.add(notebook, 4)
    print("Added 4 x Notebook A5")

    cart.add(pen, 2)
    print("Added 2 x Gel Pen (pack of 5)")

    cart.add(backpack)
    print("Added 1 x Backpack")

    cart.add(notebook, 2)
    print("Added 2 x Notebook A5")

    try:
        cart.add(lamp)
    except OutOfStockError as error:
        print(f"Error: {error}")

    try:
        cart.add(backpack, 3)
    except OutOfStockError as error:
        print(f"Error: {error}")

    cart.remove("P02", 1)
    print("Removed 1 x Gel Pen (pack of 5)")

    try:
        cart.apply_code("WELCOME")
    except ValueError as error:
        print(f"Error: {error}")

    cart.apply_code("SAVE10")
    print("Code SAVE10 applied.")

    print()
    print(cart.receipt())

    same_object = cart.get_item("P01").product is notebook

    final_total = cart.checkout()

    print()
    print(f"Checked out Rs {final_total:,}.")

    print(
        f"Stock left: Notebook A5 {notebook.stock}, "
        f"Gel Pen (pack of 5) {pen.stock}, "
        f"Backpack {backpack.stock}"
    )

    print(f"Cart is empty: {cart.is_empty()}")

    print(
        "Notebook A5 has no __dict__ (uses __slots__): "
        f"{not hasattr(notebook, '__dict__')}"
    )

    print(f"Cart line holds the catalog object: {same_object}")


if __name__ == "__main__":
    main()
