-- Season 3, lesson 1: the shop needs to know what is on the shelf.
-- You build this table yourself (Season 1, part C: CREATE TABLE, CHECK, FOREIGN KEY, STRICT).
CREATE TABLE stock (
  product_id    INTEGER PRIMARY KEY REFERENCES products(id),   -- one row per product
  units_left    INTEGER NOT NULL CHECK (units_left >= 0),       -- cups or pieces we can still sell
  reorder_level INTEGER NOT NULL CHECK (reorder_level > 0),     -- order more when units_left falls to this
  updated_on    TEXT    NOT NULL                                -- date of the last count, YYYY-MM-DD
) STRICT;

INSERT INTO stock (product_id, units_left, reorder_level, updated_on) VALUES
  (1, 40, 50, '2025-12-31'),   -- Masala Chai: below its level
  (2, 25, 20, '2025-12-31'),   -- Darjeeling Tea
  (3, 12, 20, '2025-12-31'),   -- Green Tea: below its level
  (4, 30, 15, '2025-12-31'),   -- Green Cardamom
  (5, 18, 15, '2025-12-31'),   -- Dried Ginger
  (6,  8, 30, '2025-12-31'),   -- Clay Cups: well below
  (7, 14, 10, '2025-12-31'),   -- Steel Tea Strainer
  (8,  2,  3, '2025-12-31');   -- Brass Kettle: below its level
