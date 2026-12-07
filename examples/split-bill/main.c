// Split a bill: divide bills in cents between people, losing none.
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>

static void print_money(uint64_t cents) {
    printf("%" PRIu64 ".%02" PRIu64, cents / 100, cents % 100);
}

static void print_split(uint64_t cents, uint64_t people) {
    if (people == 0) {
        printf("nobody to pay\n");
        return;
    }
    uint64_t share = cents / people, more = cents % people;
    if (more > 0) {
        printf("%" PRIu64 " x ", more);
        print_money(share + 1);
        printf(", ");
    }
    printf("%" PRIu64 " x ", people - more);
    print_money(share);
    printf("\n");
}

int main(void) {
    char *line = NULL, extra;
    size_t capacity = 0;
    while (getline(&line, &capacity, stdin) != -1) {
        uint64_t cents, people;
        if (sscanf(line, "%" SCNu64 " %" SCNu64 " %c", &cents, &people, &extra) != 2) {
            printf("not a bill\n");
            continue;
        }
        print_money(cents);
        printf(": ");
        print_split(cents, people);
    }
    free(line);
    return 0;
}
