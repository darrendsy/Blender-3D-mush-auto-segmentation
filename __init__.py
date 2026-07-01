# Mesh segmentation through spectral clustering. Based on "Segmentation of 3D
# Meshes through Spectral Clustering" by Rong Liu and Hao Zhang
# (https://doi.org/10.1109/PCCGA.2004.1348360).

bl_info = {
    "name": "3D Mesh Auto Segmentation",
    "author": "darrendys",
    "version": (0, 0, 2),
    "blender": (5, 0, 0),
    "description": "Spectral clustering mesh segmentation with eigengap auto-k",
    "category": "Mesh"}

import bpy
from . import segmentation
from . import actions
# developing purpose for reloading modules if already imported
import importlib
importlib.reload(segmentation)
importlib.reload(actions)


class MeshSegmentationSettings(bpy.types.PropertyGroup):
    action: bpy.props.EnumProperty(name ="Action",
                                   items = [('assignMaterials',
                                             "Assign materials",
                                             "Assigns a different material for "
                                             "each found segment")],
                                   description = "What to do with the "
                                                 "segmentation",
                                   default = 'assignMaterials')
    k: bpy.props.IntProperty(name = "Clusters",
                             description = "Amount of clusters",
                             min = 2,
                             default = 2)
    k_method: bpy.props.EnumProperty(name = "k method",
        items = [('fixed', "Fixed", "Use a fixed number of clusters"),
                 ('auto', "Auto", "Automatically detect number of clusters "
                                  "using eigengap heuristic")],
        description = "How to determine the number of clusters",
        default = 'fixed')
    max_k: bpy.props.IntProperty(name = "Max clusters",
                                 description = "Maximum number of clusters to "
                                               "consider when auto-detecting",
                                 min = 3,
                                 max = 20,
                                 default = 10)
    delta: bpy.props.FloatProperty(name = "Delta",
                                   description = "Set close to zero for more "
                                                 "importance on the angular "
                                                 "distance, set close to one "
                                                 "for more importance on the "
                                                 "geodesic distance.",
                                   default = 0.03,
                                   min = 0,
                                   max = 1,
                                   subtype = 'FACTOR')
    eta: bpy.props.FloatProperty(name = "Weight of convexity",
                                 description = "Set close to zero for more "
                                               "importance on concave angles, "
                                               "set close to one to treat "
                                               "concave and convex angles "
                                               "equally.",
                                 default = 0.15,
                                 min = 1e-10,
                                 max = 1,
                                 subtype = 'FACTOR')
    ev_method: bpy.props.EnumProperty(name = "EV method",
        items = [('sparse', "Sparse", "Sparse method for eigenvector "
                                      "computation (scipy.sparse.linalg.eigsh)"),
                 ('dense', "Dense", "Dense method for eigenvector computation "
                                    "(scipy.linalg.eigh)")],
        description = "Method to use for eigenvector computation. 'Sparse' "
                      "should usually preferred, as it tends to be much faster "
                      "without sacrificing quality. 'Dense' can be tried as "
                      "fallback. Default",
        default = 'sparse')
    kmeans_init: bpy.props.EnumProperty(name = "k-means initialization",
        items = [('liu_zhang', "Liu & Zhang", "Initialization by Liu & Zhang"),
                 ('kmeans++', "k-means++", "Initialization from k-means++")],
        description = "Method to use for initializing centroids for k-means.",
        default = 'liu_zhang')


# Whitelist of permitted action names to prevent arbitrary attribute access
_ALLOWED_ACTIONS = frozenset(['assignMaterials'])


class MeshSegmentation(bpy.types.Operator):
    """Segment a mesh"""

    bl_idname = "mesh.mesh_segmentation"
    bl_label = "Segment Mesh"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        """Segments the active mesh"""
        obj = context.active_object
        if obj is None or obj.type != 'MESH':
            self.report({'ERROR'}, "No active mesh object")
            return {'CANCELLED'}

        settings = context.scene.mesh_seg_settings

        # validate action against whitelist before dispatch
        if settings.action not in _ALLOWED_ACTIONS:
            self.report({'ERROR'},
                        f"Unknown action: {settings.action}")
            return {'CANCELLED'}
        action_func = getattr(actions, settings.action, None)
        if action_func is None or not callable(action_func):
            self.report({'ERROR'},
                        f"Action not callable: {settings.action}")
            return {'CANCELLED'}

        # ensure Object Mode for safe mesh data access
        bpy.ops.object.mode_set(mode='OBJECT')

        print(f"mesh_segmentation: k={settings.k}  k_method={settings.k_method}"
              f"  max_k={settings.max_k}  delta={settings.delta:.3f}"
              f"  eta={settings.eta:.3f}")

        segmentation.segment_mesh(mesh = obj.data,
                                   k = settings.k,
                                   k_method = settings.k_method,
                                   max_k = settings.max_k,
                                   coefficients = (settings.delta,
                                                   settings.eta),
                                   action = action_func,
                                   ev_method = settings.ev_method,
                                   kmeans_init = settings.kmeans_init)

        # switch back to Edit Mode for visual feedback
        bpy.ops.object.mode_set(mode='EDIT')
        return {'FINISHED'}

    def invoke(self, context, event):
        if context.active_object is not None and \
           context.active_object.type == 'MESH':
            return self.execute(context)
        else:
            self.report({'ERROR'}, "Selected object is not a mesh!")
            return {'CANCELLED'}


class VIEW3D_PT_mesh_segmentation(bpy.types.Panel):
    bl_category = "AutoSeg"
    bl_label = "Segmentation"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_context = 'mesh_edit'

    @classmethod
    def poll(cls, context):
        return (context.active_object is not None
                and context.active_object.type == 'MESH')

    def draw(self, context):
        layout = self.layout
        settings = context.scene.mesh_seg_settings

        layout.prop(settings, "action")
        layout.prop(settings, "k_method")
        if settings.k_method == 'fixed':
            layout.prop(settings, "k")
        else:
            layout.prop(settings, "max_k")
        layout.prop(settings, "delta")
        layout.prop(settings, "eta")
        layout.prop(settings, "ev_method")
        layout.prop(settings, "kmeans_init")
        layout.separator()
        layout.operator("mesh.mesh_segmentation", text="Segment Mesh")


def register():
    """Registers the addon in blender"""
    bpy.utils.register_class(MeshSegmentationSettings)
    bpy.utils.register_class(MeshSegmentation)
    bpy.utils.register_class(VIEW3D_PT_mesh_segmentation)
    bpy.types.Scene.mesh_seg_settings = bpy.props.PointerProperty(
        type=MeshSegmentationSettings)


def unregister():
    """Unregisters the addon from blender"""
    del bpy.types.Scene.mesh_seg_settings
    bpy.utils.unregister_class(VIEW3D_PT_mesh_segmentation)
    bpy.utils.unregister_class(MeshSegmentation)
    bpy.utils.unregister_class(MeshSegmentationSettings)


# developing purpose for registering when run from blender texteditor
if __name__ == "__main__":
    register()
