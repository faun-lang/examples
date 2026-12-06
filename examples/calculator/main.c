// Calculator: work out a sum a line, such as `2 * (3 + 4)`.
#include <ctype.h>
#include <inttypes.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>

// Each of these moves `at` past what it reads, and returns whether it could.
static bool sum(const char **at, int64_t *value);

static bool accept(const char **at, char c) {
    while (**at == ' ') ++*at;
    if (**at != c) return false;
    ++*at;
    return true;
}

static bool atom(const char **at, int64_t *value) {
    if (accept(at, '(')) return sum(at, value) && accept(at, ')');
    if (!isdigit((unsigned char)**at)) return false;
    for (*value = 0; isdigit((unsigned char)**at); ++*at) *value = *value * 10 + (**at - '0');
    return true;
}

static bool product(const char **at, int64_t *value) {
    int64_t next;
    if (!atom(at, value)) return false;
    while (accept(at, '*')) {
        if (!atom(at, &next)) return false;
        *value *= next;
    }
    return true;
}

static bool sum(const char **at, int64_t *value) {
    int64_t next;
    if (!product(at, value)) return false;
    for (;;) {
        bool adding = accept(at, '+');
        if (!adding && !accept(at, '-')) return true;
        if (!product(at, &next)) return false;
        *value += adding ? next : -next;
    }
}

int main(void) {
    char *line = NULL;
    size_t capacity = 0;
    while (getline(&line, &capacity, stdin) != -1) {
        const char *at = line;
        int64_t value;
        if (sum(&at, &value) && (accept(&at, '\n') || !*at)) printf("%" PRId64 "\n", value);
        else puts("error");
    }
    free(line);
    return 0;
}
