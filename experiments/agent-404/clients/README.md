# AIBITIOUS 404 clients

Both clients send inputs to [AIBITIOUS 404](https://aibitious.com/404/). Use only public rules and synthetic data. No credentials. Rate limits apply. A parser simulation does not establish access rights. Wildcard and end-anchor matching may differ across crawlers.

Install the checkout from this directory with `python -m pip install .` or `npm install ./` from a consuming project pointing at this directory.

```python
from aibitious404 import robots
print(robots("User-agent: *\nDisallow: /internal", ["/", "/internal"])["details"])
```

```js
import {robots} from "aibitious-404-lab";
console.log((await robots("User-agent: *\nDisallow: /internal", ["/", "/internal"])).details);
```

Use `check(tool, data)` with a [validator slug](https://aibitious.com/404/v1/lab/catalog). For the [22 simulations](https://aibitious.com/404/v1/wave2/catalog) pass `group="wave2"` in Python or a third argument of `"wave2"` in JavaScript. Supply the REST body directly.
