import {
  type Values,
  ValueTypeName,
  ComplexValueTypeName,
  type Context,
  PRINTER_SERVICE_ID,
  type PrinterService,
  type SubCommand,
} from "@flowscripter/dynamic-cli-framework";

const discriminated: SubCommand = {
  name: "discriminated",
  description:
    "Demonstrates a discriminated complex option, where one property selects which group of properties applies",
  options: [
    {
      name: "shape",
      description: "The shape to describe",
      type: ComplexValueTypeName.COMPLEX,
      discriminator: "kind",
      properties: [
        {
          name: "kind",
          description: "Shape kind",
          type: ValueTypeName.STRING,
          allowableValues: ["circle", "rectangle"],
        },
        {
          name: "circle",
          description: "Circle radius",
          type: ValueTypeName.NUMBER,
        },
        {
          name: "rectangle",
          description: "Rectangle dimensions",
          type: ComplexValueTypeName.COMPLEX,
          properties: [
            {
              name: "width",
              description: "Rectangle width",
              type: ValueTypeName.NUMBER,
            },
            {
              name: "height",
              description: "Rectangle height",
              type: ValueTypeName.NUMBER,
            },
            {
              name: "label",
              description: "Rectangle label",
              type: ValueTypeName.STRING,
              isOptional: true,
              defaultValue: "box",
            },
          ],
        },
      ],
    },
  ],
  positionals: [],
  usageExamples: [
    {
      exampleArguments: "--shape.circle=2 --shape.kind=circle",
      description: "A simple group, with the discriminator given last",
      output: ['Shape: {"kind":"circle","circle":2}'],
    },
    {
      exampleArguments:
        "--shape.kind=rectangle --shape.rectangle.width=3 --shape.rectangle.height=4",
      description:
        "A complex group, with the optional label taking its default",
      output: [
        'Shape: {"kind":"rectangle","rectangle":{"width":3,"height":4,"label":"box"}}',
      ],
    },
  ],
  async execute(context: Context, argumentValues: Values): Promise<void> {
    const printerService = context.getServiceById(
      PRINTER_SERVICE_ID,
    ) as PrinterService;

    await printerService.print(
      `Shape: ${JSON.stringify(argumentValues["shape"])}\n`,
    );
  },
};

export default discriminated;
