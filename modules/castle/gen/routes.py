# Last pass over the ways a player walks: decoration must never stand in a door or eat the head room of a stair.
carve(-1, 81, 33, 1, 86, 36)                                                   # great door
arch(21, 18, 23, 22, 81, 5); rug(21, 19, 23, 20, 81, 'red')                   # entrance hall to lobby
door_r(0, -70, P2, 6, 10, 3, 101, 4); carve(-1, 101, -62, 1, 104, -58)         # headmaster's tower, foot of the spiral
for i in range(6): carve(-35, 97 + i, -58 - i, -34, 101 + i, -58 - i)          # stair behind the tapestry
box(-27, 120, -19, -25, 120, -17, FLOOR); carve(-27, 121, -19, -25, 123, -17)  # top of the Odd Stair
carve(66, 81, 30, 70, 82, 30); box(66, 80, 30, 70, 80, 30, FLOOR)              # postern
for y in (81, 91): opening(-37, 10, -36, 11, y, 3)                             # the corridors north of the two west classrooms
door_r(0, -70, P2, 5, 10, 3, 81, 4); carve(-1, 81, -62, 1, 84, -58)            # the well under the headmaster's tower
for s in (-1, 1):                                                              # first floors of the two house towers
    opening(s * 57, -54, s * 65, -52, 91, 4)
# Gryffindor practice loft (east): straw and targets; Ravenclaw kite loft (west): paper and looms
for i, a, x, z in around(70, -60, 6, 8, .4):
    if empty(x, 91, z) and x > 66: block3(x, 91, z, 'training_dummy', facing_to(x, z, 70, -60)) if i % 2 else put(x, 91, z, 'hay_block[axis=y]')
fillm(disc(70, -60, 2), 91, 91, 'yellow_carpet'); fillm(disc(70, -60, 0), 91, 91, 'red_carpet'); hang(70, 96, -60, 100, 'lantern'); crest(70, 95, -67, 'south', GRYFF) if empty(70, 95, -67) else None
for i, a, x, z in around(-70, -60, 6, 8, .4):
    if empty(x, 91, z) and x < -66: spot(x, 91, z, ('globe', 'scales', 'telescope', 'book_pile')[i % 4] if i % 4 != 2 else 'parchment', 'south', i, on='round_table', ov=2)
fillm(disc(-70, -60, 2), 91, 91, 'blue_carpet'); hang(-70, 96, -60, 100)
for i, (x, y, z, c) in enumerate(((-73, 96, -62, 'blue'), (-67, 97, -63, 'light_blue'), (-72, 97, -56, 'orange'))): prop(x, y, z, 'hanging_lamp', 'north', 0); [put(x, j, z, 'iron_chain[axis=y,waterlogged=false]') for j in range(y + 1, 100)]
# foot of the Odd Stair: everything the stair has ever been asked to wait for
door_r(-34, -18, 0, 4, 7, 3, 81, 3)
for i, a, x, z in around(-34, -18, 4.4, 9, .7):
    if empty(x, 81, z) and x < -31: prop(x, 81, z, 'junk_heap', 'east', i)
rug(-36, -19, -33, -17, 81, 'gray'); hang(-34, 86, -18, 90)

# ---------- the doors of the four common rooms: three wide, four high; front is the side people come from
def house_door(house, x, z, y, front):
    """x is the wall plane, z the northern cell of the three; whatever else is open in that plane is walled up."""
    for k in range(-3, 6):
        for j in range(0, 8):
            if A[x - X0, y + j - Y0, z + k - Z0] < 2 and not (0 <= k < 3 and j < 4) and any(A[x - X0, y + j - Y0, q - Z0] < 2 for q in range(z, z + 3)): put(x, y + j, z + k, WALL)
    for k in range(3):
        for j in range(4):
            col = 2 - k if front == 'east' else k                  # part counts from the left of somebody who stands in front
            put(x, y + j, z + k, f'hogwarts_saga:house_door[facing={front},house={house},open=false,part={col + 3 * j}]')
house_door(0, 64, -55, 101, 'west'); house_door(2, -64, -55, 101, 'east'); house_door(1, 59, -5, 71, 'west'); house_door(3, -57, 3, 66, 'east')
