# geo-primitive-cad

Give AI agents the ability to build 3D models from primitive shapes.

The Agent only produces a simple JSON. This project converts it into a 3D model (STL / STEP / SVG).

## How it works

1. The Agent describes a model as JSON.
2. This engine validates the JSON.
3. CadQuery builds the 3D shape.
4. Output: STL (for 3D printing) + STEP (for CAD) + SVG (for preview).

## Quick start

Install dependencies:

pip install -r requirements.txt

Build an example:

python run.py examples/tree.json

Outputs: tree.stl, tree.step, tree.svg

## The JSON format

A model is a JSON object with a name and a list of parts.

Each part has:

- shape: one of box, cylinder, sphere, cone, torus
- at: [x, y, z], the center of the shape in millimeters
- operation: add (default), cut, or intersect
- rotate: optional [rx, ry, rz] in degrees
- shape-specific parameters

Shape parameters:

- box: width, depth, height
- cylinder: radius, height
- sphere: radius
- cone: radius1, radius2, height
- torus: radius1, radius2

Example:

{
  "name": "tree",
  "parts": [
    {"shape": "cylinder", "radius": 3, "height": 40, "at": [0, 0, 20]},
    {"shape": "sphere", "radius": 20, "at": [0, 0, 50]}
  ]
}

## Examples included

- examples/tree.json - a tree
- examples/car.json - a car
- examples/person.json - a person
- examples/house.json - a house
- examples/chair.json - a chair
- examples/table.json - a table
- examples/cup.json - a cup
- examples/robot.json - a robot
- examples/flange.json - an industrial flange
- examples/flower.json - a flower
- examples/racecar.json - a race car
- examples/fish.json - a fish
- examples/airplane.json - an airplane
- examples/house_full.json - a detailed house
- examples/car_detailed.json - a detailed car
- examples/person_detailed.json - a detailed person
- examples/tree_detailed.json - a detailed tree
- examples/robot_detailed.json - a detailed robot
- examples/ship.json - a ship
- examples/flower_detailed.json - a detailed flower
- examples/fighter_jet.json - a fighter jet
- examples/gun.json - a gun
- examples/gun_ultra.json - an ultra-detailed gun
- examples/gun_max.json - a maximum-detail gun
- examples/clay_jar.json - a clay jar
- examples/clay_jar_max.json - a maximum-detail clay jar

## How the Agent uses it

The Agent reads SKILL.md. It writes a JSON file (model.json), then runs:

python run.py model.json

The output is model.stl, model.step, and model.svg.

## Project structure

- schema.py - validates the JSON
- builder.py - converts JSON into a CadQuery model
- run.py - entry point: reads JSON, builds, exports
- SKILL.md - instructions for the Agent
- examples/ - sample JSON models
- .github/workflows/test.yml - GitHub Actions that build all examples

## Why

Most CAD Agent tools return raw output, and the Agent cannot tell where it went wrong. This project turns errors into readable JSON so the Agent can fix itself.

## License

MIT
