drop table if exists users;
drop table if exists user_role;
drop table if exists restaurant;
drop table if exists meal;
drop table if exists delivery_stats;
drop table if exists orders;
drop table if exists order_items;
drop table if exists images;

create table users
(
    id        integer primary key autoincrement,
    username  text not null,
    email     text not null,
    password  text not null,
    phone     text not null,
    address   text not null,
    wannabe_courier integer,
    user_role integer,
    foreign key (user_role) references user_role (id)
);

create table user_role
(
    id   integer primary key autoincrement,
    name text not null
);

create table delivery_stats
(
    id            integer primary key autoincrement,
    pickup_time   DATETIME   ,
    delivery_time DATETIME   ,
    distance      double
);

create table orders
(
    id               integer primary key autoincrement,
    total_price      double not null,
    status           text   not null,
    payment_method   text   not null,
    delivery_address text   not null,
    created_at       text   not null,
    user             integer,
    delivery_stat    integer,
    courier          integer,
    restaurant_id    integer,
    foreign key (user) references users (id),
    foreign key (delivery_stat) references delivery_stats (id),
    foreign key (courier) references users (id),
    foreign key (restaurant_id) references restaurant (id)
);

create table restaurant
(
    id              integer primary key autoincrement,
    name            text   not null,
    description     text   not null,
    is_approved     int    not null,
    address         text   not null,
    phone           text   not null,
    commission_rate double not null,
    owner_id        integer,
    foreign key (owner_id) references users (id)
);

create table meal
(
    id           integer primary key autoincrement,
    name         text   not null,
    description  text   not null,
    price        double not null,
    is_available int    not null,
    is_special   int    not null,
    valid_from   text   not null,
    valid_to     text   not null,
    restaurant   integer,
    image        integer,
    foreign key (image) references images (id),
    foreign key (restaurant) references restaurant (id)
);

create table order_items
(
    id         integer primary key autoincrement,
    quantity   integer not null,
    unit_price double  not null,
    meal       integer,
    order_id   integer,
    foreign key (meal) references meal (id),
    foreign key (order_id) references orders (id)
);

create table images
(
    id integer primary key autoincrement,
    name text not null,
    data blob not null,
    mimetype text not null
);

insert into user_role (name)
values ('admin');
insert into user_role (name)
values ('user');
insert into user_role (name)
values ('restaurant');
insert into user_role (name)
values ('courier');

insert into users (username, email, password, phone, address, user_role)
values ('admin', 'admin@uhf.com', '74baeb21265087ea11e1555f2b1489ae16c00cbdd5b78f0c3eedd6c0c8be3a41', '123456789',
        'everywhere', 1);
insert into users (username, email, password, phone, address, user_role)
values ('john', 'john@uhf.com', '87db049e442d9562038011a70fd85a9ac45875dd497f469437f25cfe30df3125', '123456789',
        'nowhere', 2);
insert into users (username, email, password, phone, address, user_role)
values ('restaurant', 'restaurant@uhf.com', '87db049e442d9562038011a70fd85a9ac45875dd497f469437f25cfe30df3125',
        '123456789', 'paris', 3);
insert into users (username, email, password, phone, address, user_role)
values ('courier', 'courier@uhf.com', '87db049e442d9562038011a70fd85a9ac45875dd497f469437f25cfe30df3125', '123456789',
        'not in paris', 4);

insert into restaurant (name, description, is_approved, address, phone, commission_rate, owner_id)
values ('KFC', 'Fried chicken', 1, 'Paris', '123456789', 0.5, 1);
insert into restaurant (name, description, is_approved, address, phone, commission_rate, owner_id)
values ('McDonalds', 'Beesechurger', 1, 'Dallas', '123456789', 0.8, 3);

INSERT INTO meal (name, description, price, is_available, is_special, valid_from, valid_to, image, restaurant)
VALUES ('Original Recipe Bucket', '8 pieces of our original recipe chicken', 15.99, 1, 0, '2024-01-01', '2025-12-31', 0, 1);

INSERT INTO meal (name, description, price, is_available, is_special, valid_from, valid_to, image, restaurant)
VALUES ('Zinger Burger', 'Spicy chicken burger with lettuce and mayo', 7.99, 1, 0, '2024-01-01', '2025-12-31', 0, 1);

INSERT INTO meal (name, description, price, is_available, is_special, valid_from, valid_to, image, restaurant)
VALUES ('Exclusive Colonel Special', 'Limited time offer: 12 pieces with secret herbs blend', 24.99, 1, 1, '2024-01-01', '2025-12-31', 0, 1);

INSERT INTO meal (name, description, price, is_available, is_special, valid_from, valid_to, image, restaurant)
VALUES ('Big Mac', 'Classic double-decker burger with special sauce', 6.99, 1, 0, '2024-01-01', '2025-12-31', 0, 2);

INSERT INTO meal (name, description, price, is_available, is_special, valid_from, valid_to, image, restaurant)
VALUES ('McNuggets', '10 piece chicken nuggets with sauce', 8.99, 1, 0, '2024-01-01', '2025-12-31', 0, 2);

INSERT INTO meal (name, description, price, is_available, is_special, valid_from, valid_to, image, restaurant)
VALUES ('Lunar New Year Box', 'Special edition: 20 nuggets, 2 large fries, 4 drinks', 29.99, 1, 1, '2024-01-20', '2024-02-20', 0, 2);
