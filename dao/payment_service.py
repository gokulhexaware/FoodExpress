from exception.food_express_errors import PaymentDeclinedError
class PaymentService:
    def charge(self, amount, card_number):
        digits = str(card_number).replace(" ", "")
        if amount <= 0 or not digits.isdigit() or len(digits) != 16 or digits.endswith("0000"):
            raise PaymentDeclinedError(f"Payment of Rs.{amount:.2f} was declined for the given card")
        return True
