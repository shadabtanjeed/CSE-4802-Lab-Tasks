int main()
{
    /* Keywords and Identifiers */
    int a = 10;
    float b = 3.14;
    if (a >= b && b != 0)
    {
        a++;
    }
    else
    {
        b = b * 2.5;
    }

    /* Operators */
    int res = (a + 5) - (b / 2) % 3;      /* Arithmetic */
    res += 10;                            /* Assignment */
    int check = (a > 5) || !(b < 1);      /* Logical & Relational */
    int bits = (a & 1) | (b ^ 0xFF) << 2; /* Bitwise */

    /* Constants and Delimiters */
    char grade = 'A';
    char *msg = "Success";
    int arr[5] = {1, 2, 3};

    /* Error Cases */
    int 9invalid = 100;    /* Error: Invalid Identifier (starts with digit) */
    float bad_num = 1.2.3; /* Error: Invalid Numeric Format */
    char unknown = @;      /* Error: Unknown Symbol */

    return 0;
}
