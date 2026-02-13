# YAML Basics for Kubernetes

YAML (YAML Ain't Markup Language) is the configuration language used by Kubernetes.

## Basic Syntax

```yaml
# This is a comment

# Key-value pairs
name: John
age: 25
active: true

# Strings (quotes optional unless special characters)
message: Hello World
quoted: "contains: special chars"

# Numbers
count: 42
price: 19.99

# Null
value: null
```

## Indentation

YAML uses **spaces** (never tabs!) for nesting. Usually 2 spaces:

```yaml
person:
  name: John
  address:
    street: 123 Main St
    city: Springfield
```

## Lists (Arrays)

```yaml
# Inline
colors: [red, green, blue]

# Block style (more common in K8s)
fruits:
  - apple
  - banana
  - cherry
```

## Nested Objects

```yaml
metadata:
  name: my-pod
  labels:
    app: backend
    tier: api
```

## List of Objects

```yaml
containers:
  - name: api
    image: task-api:1.0
    ports:
      - containerPort: 5000
  - name: sidecar
    image: logger:1.0
```

## Multi-line Strings

```yaml
# Literal block (preserves newlines)
description: |
  This is line 1.
  This is line 2.
  This is line 3.

# Folded block (joins lines)
description: >
  This is all
  on one
  line.
```

## Multiple Documents in One File

Use `---` to separate documents:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: config-a
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: config-b
```

## Kubernetes YAML Template

Every K8s resource follows this pattern:

```yaml
apiVersion: <version>    # API version (v1, apps/v1, batch/v1)
kind: <type>             # Resource type (Pod, Deployment, Service)
metadata:                # Resource identity
  name: <name>           # Required: unique name
  namespace: <ns>        # Optional: namespace (default: "default")
  labels:                # Optional: key-value tags
    key: value
spec:                    # Desired state (varies by kind)
  ...
```

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| Using tabs | Use spaces only |
| Wrong indentation | Keep consistent (2 spaces) |
| Missing `---` separator | Add between documents |
| Unquoted special values (`yes`, `no`, `true`) | Quote them: `"yes"` |
| Numbers as strings | Quote them: `"8080"` for env vars |
