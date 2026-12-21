# build every figure, table and count into figures/_outputs/
default:
    cd figures/charting && just build
    cd figures/prisma && just
    cd figures/energy && just
    cd figures/workflows && just

# check the field types against Table.csv and the codebook
test:
    cd figures/charting && just test

clean:
    rm -rf figures/_outputs
