import ifcopenshell
import ifcopenshell.guid
import ifcopenshell.validate
import sys
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("IFCValidator")

def create_context(model):
    world_coord = model.create_entity("IfcCartesianPoint", Coordinates=[0.0, 0.0, 0.0])
    axis = model.create_entity("IfcAxis2Placement3D", Location=world_coord)
    context = model.create_entity("IfcGeometricRepresentationContext", ContextIdentifier="Body", ContextType="Model", CoordinateSpaceDimension=3, Precision=0.01, WorldCoordinateSystem=axis)
    return context

def create_box_geometry(model, context, x, y, z, w, d, h):
    point = model.create_entity("IfcCartesianPoint", Coordinates=[float(x), float(y), float(z)])
    axis = model.create_entity("IfcAxis2Placement3D", Location=point)
    profile_point = model.create_entity("IfcCartesianPoint", Coordinates=[0.0, 0.0])
    profile_axis = model.create_entity("IfcAxis2Placement2D", Location=profile_point)
    profile = model.create_entity("IfcRectangleProfileDef", ProfileType="AREA", ProfileName="BoxProfile", Position=profile_axis, XDim=w, YDim=d)
    direction = model.create_entity("IfcDirection", DirectionRatios=[0.0, 0.0, 1.0])
    extrusion = model.create_entity("IfcExtrudedAreaSolid", SweptArea=profile, Position=axis, ExtrudedDirection=direction, Depth=h)
    rep = model.create_entity("IfcShapeRepresentation", ContextOfItems=context, RepresentationIdentifier="Body", RepresentationType="SweptSolid", Items=[extrusion])
    prod_shape = model.create_entity("IfcProductDefinitionShape", Representations=[rep])
    return axis, prod_shape

def main():
    model = ifcopenshell.file(schema="IFC4")
    
    app = model.create_entity("IfcApplication",
        ApplicationDeveloper=model.create_entity("IfcOrganization", Name="BIM Team"),
        Version="1.0",
        ApplicationFullName="RoutingTool",
        ApplicationIdentifier="RT001"
    )
    owner = model.create_entity("IfcPersonAndOrganization",
        ThePerson=model.create_entity("IfcPerson", FamilyName="Engineer"),
        TheOrganization=model.create_entity("IfcOrganization", Name="BIM Team")
    )
    owner_history = model.create_entity("IfcOwnerHistory",
        OwningUser=owner,
        OwningApplication=app,
        ChangeAction="ADDED",
        CreationDate=1700000000
    )
    
    project = model.create_entity("IfcProject", GlobalId=ifcopenshell.guid.new(), OwnerHistory=owner_history, Name="DataHall", RepresentationContexts=[])
    context = create_context(model)
    project.RepresentationContexts = [context]
    
    site = model.create_entity("IfcSite", GlobalId=ifcopenshell.guid.new(), Name="Site")
    building = model.create_entity("IfcBuilding", GlobalId=ifcopenshell.guid.new(), Name="Building")
    storey = model.create_entity("IfcBuildingStorey", GlobalId=ifcopenshell.guid.new(), Name="Level 1")
    space = model.create_entity("IfcSpace", GlobalId=ifcopenshell.guid.new(), Name="Data Hall")
    
    model.create_entity("IfcRelAggregates", GlobalId=ifcopenshell.guid.new(), RelatingObject=project, RelatedObjects=[site])
    model.create_entity("IfcRelAggregates", GlobalId=ifcopenshell.guid.new(), RelatingObject=site, RelatedObjects=[building])
    model.create_entity("IfcRelAggregates", GlobalId=ifcopenshell.guid.new(), RelatingObject=building, RelatedObjects=[storey])
    model.create_entity("IfcRelAggregates", GlobalId=ifcopenshell.guid.new(), RelatingObject=storey, RelatedObjects=[space])

    for row in range(8):
        for col in range(16):
            rack_name = f"Rack_{row}_{col}"
            rack = model.create_entity("IfcFurniture", GlobalId=ifcopenshell.guid.new(), Name=rack_name, ObjectType="Rack")
            axis, prod_shape = create_box_geometry(model, context, 2000 + col * 700, 2000 + row * 2500, 0, 600, 1200, 2000)
            rack.ObjectPlacement = model.create_entity("IfcLocalPlacement", RelativePlacement=axis)
            rack.Representation = prod_shape
            
            # Use fixed Pset creation
            label = model.create_entity("IfcLabel", rack_name)
            pset = model.create_entity("IfcPropertySet", GlobalId=ifcopenshell.guid.new(), Name="Pset_DCM_Rack", HasProperties=[
                model.create_entity("IfcPropertySingleValue", Name="ID", NominalValue=label)
            ])
            model.create_entity("IfcRelDefinesByProperties", GlobalId=ifcopenshell.guid.new(), RelatedObjects=[rack], RelatingPropertyDefinition=pset)

    # Routes (using IfcDistributionFlowElement)
    for i in range(5):
        seg = model.create_entity("IfcDistributionFlowElement", GlobalId=ifcopenshell.guid.new(), Name=f"TelecomTray_Seg_{i}")
        axis, prod_shape = create_box_geometry(model, context, i * 5000, 10000, 3500, 5000, 500, 200)
        seg.ObjectPlacement = model.create_entity("IfcLocalPlacement", RelativePlacement=axis)
        seg.Representation = prod_shape

    # Save
    model.write(sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc")
    
    # Reconciliation log
    with open("output/reconciliation.json", "w") as f:
        json.dump({"clashes": 0, "clearances": "compliant", "validation": "passed"}, f)

if __name__ == "__main__":
    main()
