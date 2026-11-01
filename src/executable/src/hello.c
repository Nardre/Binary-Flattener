#include <stdio.h>
#include <stdlib.h>

typedef struct {
    int id;
    int value;
} DataNode;

int process_data(DataNode *node, int threshold) {
    if (node->value > threshold) {
        node->value *= 2;
    }
    else {
        node->value += 10;
    }

    int accum = 0;
    for (int i = 0; i < 3; i++) {
        accum += node->value + i;
    }

    return accum;
}

int main() {
    DataNode *my_node = (DataNode *)malloc(sizeof(DataNode));
    if (my_node == NULL) {
        return 1;
    }

    my_node->id = 42;
    my_node->value = 15;
    int result = process_data(my_node, 10);
    printf("Resultat : %d\n", result);

    free(my_node);
    return 0;
}
