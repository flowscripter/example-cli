Feature: Discriminated complex option

  @requires_tty
  Scenario: Prompting for a simple group asks the discriminator then only that group
    When the executable is launched interactively with "demo:discriminated"
    And the user is asked "Shape kind"
    And the user selects "circle"
    And the user is asked "Circle radius"
    And the user answers "2"
    Then the executable should complete with exit code 0
    And the executable should have output "Shape: {"kind":"circle","circle":2}"
    And the executable should not have output "Specify"
    And the executable should not have output "Rectangle"

  @requires_tty
  Scenario: Prompting for a complex group asks the discriminator then only that group's fields
    When the executable is launched interactively with "demo:discriminated"
    And the user is asked "Shape kind"
    And the user selects "rectangle"
    And the user is asked "Rectangle width"
    And the user answers "3"
    And the user is asked "Rectangle height"
    And the user answers "4"
    And the user is asked "Rectangle label"
    And the user accepts the default
    Then the executable should complete with exit code 0
    And the executable should have output "Shape: {"kind":"rectangle","rectangle":{"width":3,"height":4,"label":"box"}}"
    And the executable should not have output "Specify"
    And the executable should not have output "Circle radius"

  Scenario: A simple group on the command line with the discriminator last
    When the executable is launched with "demo:discriminated --shape.circle=2 --shape.kind=circle"
    Then the executable should complete with exit code 0
    And the executable should have output "Shape: {"kind":"circle","circle":2}"

  Scenario: A complex group on the command line with the discriminator last
    When the executable is launched with "demo:discriminated --shape.rectangle.width=3 --shape.rectangle.height=4 --shape.rectangle.label=door --shape.kind=rectangle"
    Then the executable should complete with exit code 0
    And the executable should have output "Shape: {"kind":"rectangle","rectangle":{"width":3,"height":4,"label":"door"}}"

  Scenario: A missing simple group is an invalid argument
    When the executable is launched with "demo:discriminated --shape.kind=circle"
    Then the executable should complete with exit code 1
    And the executable should have output "shape.circle (missing value)"

  Scenario: A missing field in a complex group is an invalid argument
    When the executable is launched with "demo:discriminated --shape.kind=rectangle --shape.rectangle.width=3"
    Then the executable should complete with exit code 1
    And the executable should have output "shape.rectangle.height (missing value)"

  Scenario: A complex group not selected by the discriminator is an invalid argument
    When the executable is launched with "demo:discriminated --shape.kind=circle --shape.circle=2 --shape.rectangle.width=3"
    Then the executable should complete with exit code 1
    And the executable should have output "shape.rectangle='{"width":"3"}' (illegal value)"

  Scenario: A simple group not selected by the discriminator is an invalid argument
    When the executable is launched with "demo:discriminated --shape.kind=rectangle --shape.rectangle.width=3 --shape.rectangle.height=4 --shape.circle=1"
    Then the executable should complete with exit code 1
    And the executable should have output "shape.circle='1' (illegal value)"
