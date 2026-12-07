# split-the-bill

Split a restaurant bill between friends: evenly, or by what each person
had, with tax and tip. Plain Python 3, nothing to install.

```sh
python3 -m splitbill.server          # then open http://localhost:8000
```

Open `http://localhost:8000/?total=100&people=3` to split right away.

## API

```sh
curl 'localhost:8000/api/split?total=100&people=3&tax=8.25&tip=18'
curl localhost:8000/api/items -d '{"people": 3, "items": [{"price": 25}, {"price": 14.99, "eaters": [0]}], "tip": 18}'
```

Both answer with the bill and each person's share, in dollars and in cents.

## Tests

```sh
python3 -m unittest -v
```
