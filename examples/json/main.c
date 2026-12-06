// JSON: parse an array of users, keep the active ones, give each the total of
// its scores, and print them.
#include <inttypes.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef enum { NUL, BOOL, INT, STRING, ARRAY, OBJECT } Kind;

typedef struct Json {
    Kind kind;
    union {
        bool boolean;
        int64_t integer;
        char *string;
        struct {
            size_t length, capacity;
            struct Json *values;
            char **names; // an object's, beside its values
        };
    };
} Json;

static void fail(const char *message) {
    fprintf(stderr, "%s\n", message);
    exit(1);
}

static void push(Json *json, char *name, Json value) {
    if (json->length == json->capacity) {
        json->capacity = json->capacity ? 2 * json->capacity : 4;
        json->values = realloc(json->values, json->capacity * sizeof *json->values);
        if (json->kind == OBJECT)
            json->names = realloc(json->names, json->capacity * sizeof *json->names);
    }
    if (json->kind == OBJECT) json->names[json->length] = name;
    json->values[json->length++] = value;
}

// Where in the text the parser is; the text ends in a nul.
static const char *at;

static void skip_space(void) {
    while (*at == ' ' || *at == '\n' || *at == '\r' || *at == '\t') at++;
}

static bool accept(char c) {
    skip_space();
    if (*at != c) return false;
    at++;
    return true;
}

static void expect(const char *text) {
    size_t length = strlen(text);
    if (strncmp(at, text, length)) fail("unexpected token");
    at += length;
}

static char unescape(char c) {
    switch (c) {
    case '"': case '\\': case '/': return c;
    case 'b': return '\b';
    case 'f': return '\f';
    case 'n': return '\n';
    case 'r': return '\r';
    case 't': return '\t';
    }
    fail("invalid escape");
    return 0;
}

static char *parse_string(void) {
    if (!accept('"')) fail("expected a string");
    const char *end = at;
    while (*end != '"') {
        if (*end == '\\') end++;
        if (!*end) fail("unexpected end");
        end++;
    }
    char *string = malloc(end - at + 1);
    size_t length = 0;
    for (; at < end; at++) string[length++] = *at == '\\' ? unescape(*++at) : *at;
    string[length] = '\0';
    at++;
    return string;
}

static Json parse_value(void) {
    Json json = {0};
    skip_space();
    switch (*at) {
    case 'n':
        expect("null");
        return json;
    case 't':
        expect("true");
        return (Json){.kind = BOOL, .boolean = true};
    case 'f':
        expect("false");
        return (Json){.kind = BOOL, .boolean = false};
    case '"':
        return (Json){.kind = STRING, .string = parse_string()};
    case '[':
        at++;
        json.kind = ARRAY;
        if (accept(']')) return json;
        do push(&json, NULL, parse_value());
        while (accept(','));
        if (!accept(']')) fail("expected a comma or ]");
        return json;
    case '{':
        at++;
        json.kind = OBJECT;
        if (accept('}')) return json;
        do {
            char *name = parse_string();
            if (!accept(':')) fail("expected a colon");
            push(&json, name, parse_value());
        } while (accept(','));
        if (!accept('}')) fail("expected a comma or }");
        return json;
    }
    char *end;
    int64_t integer = strtoll(at, &end, 10);
    if (end == at) fail("unexpected token");
    at = end;
    return (Json){.kind = INT, .integer = integer};
}

static void print_string(const char *string) {
    putchar('"');
    for (; *string; string++) {
        switch (*string) {
        case '"': fputs("\\\"", stdout); break;
        case '\\': fputs("\\\\", stdout); break;
        case '\b': fputs("\\b", stdout); break;
        case '\f': fputs("\\f", stdout); break;
        case '\n': fputs("\\n", stdout); break;
        case '\r': fputs("\\r", stdout); break;
        case '\t': fputs("\\t", stdout); break;
        default: putchar(*string);
        }
    }
    putchar('"');
}

static void print_json(const Json *json) {
    switch (json->kind) {
    case NUL: fputs("null", stdout); break;
    case BOOL: fputs(json->boolean ? "true" : "false", stdout); break;
    case INT: printf("%" PRId64, json->integer); break;
    case STRING: print_string(json->string); break;
    case ARRAY:
    case OBJECT:
        putchar(json->kind == ARRAY ? '[' : '{');
        for (size_t i = 0; i < json->length; i++) {
            if (i) putchar(',');
            if (json->kind == OBJECT) {
                print_string(json->names[i]);
                putchar(':');
            }
            print_json(&json->values[i]);
        }
        putchar(json->kind == ARRAY ? ']' : '}');
    }
}

static void free_json(Json *json) {
    if (json->kind == STRING) free(json->string);
    if (json->kind != ARRAY && json->kind != OBJECT) return;
    for (size_t i = 0; i < json->length; i++) {
        if (json->kind == OBJECT) free(json->names[i]);
        free_json(&json->values[i]);
    }
    free(json->values);
    free(json->names);
}

static const Json *get(const Json *json, const char *name) {
    if (json->kind == OBJECT)
        for (size_t i = 0; i < json->length; i++)
            if (!strcmp(json->names[i], name)) return &json->values[i];
    return NULL;
}

static bool is_active(const Json *user) {
    const Json *active = get(user, "active");
    return active && active->kind == BOOL && active->boolean;
}

static int64_t total(const Json *user) {
    const Json *scores = get(user, "scores");
    int64_t total = 0;
    if (scores && scores->kind == ARRAY)
        for (size_t i = 0; i < scores->length; i++)
            if (scores->values[i].kind == INT) total += scores->values[i].integer;
    return total;
}

static char *read_all(void) {
    size_t length = 0, capacity = 65536, read;
    char *text = malloc(capacity);
    while ((read = fread(text + length, 1, capacity - length - 1, stdin)) > 0) {
        length += read;
        if (length + 1 == capacity) text = realloc(text, capacity *= 2);
    }
    text[length] = '\0';
    return text;
}

int main(void) {
    char *text = read_all();
    at = text;
    Json users = parse_value();
    skip_space();
    if (*at || users.kind != ARRAY) fail("expected one array");
    free(text);

    Json kept = {.kind = ARRAY};
    for (size_t i = 0; i < users.length; i++) {
        Json *user = &users.values[i];
        if (is_active(user)) {
            push(user, strdup("total"), (Json){.kind = INT, .integer = total(user)});
            push(&kept, NULL, *user);
        } else {
            free_json(user);
        }
    }
    free(users.values);
    print_json(&kept);
    putchar('\n');
    free_json(&kept);
    return 0;
}
