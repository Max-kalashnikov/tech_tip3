class CustomExceptionA(Exception):
    status_code = 400
    error_code = "CUSTOM_A"
    message = "Condition for operation A is not met"


class CustomExceptionB(Exception):
    status_code = 404
    error_code = "CUSTOM_B"
    message = "Requested resource was not found"
