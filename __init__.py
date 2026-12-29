import os
import traceback

from server import PromptServer
from aiohttp import web

HAS_TKINTER = False
try:
    import tkinter as tk
    from tkinter import filedialog
    HAS_TKINTER = True
except ImportError:
    pass  # 静默放行，不要让整个节点加载失败

@PromptServer.instance.routes.post("/hx_toolbox/choose_folder")
async def choose_folder(request):
    if not HAS_TKINTER:
        return web.json_response({"path": "", "error": "当前整合包环境缺少弹窗依赖，请手动输入或粘贴文件夹路径。"})
    
    try:
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        folder_path = filedialog.askdirectory()
        root.destroy()
        return web.json_response({"path": folder_path})
    except Exception as e:
        return web.json_response({"path": "", "error": f"弹窗调用失败: {str(e)}"})


from .nodes.audio.nodes_audio_slicer import handle_audio_waveform
from .nodes.llm.nodes_model_loader_v1 import _filter_by_keyword

@PromptServer.instance.routes.post("/hx_toolbox/audio_waveform")
async def get_audio_waveform(request):
    return await handle_audio_waveform(request)


@PromptServer.instance.routes.get("/hx_toolbox/yue2_recipes")
async def yue2_recipes(request):
    """YuE2 风格配方表：前端「YuE2 风格提示」节点联动用，与 yue2_styles.RECIPES 同一数据源"""
    from .libs.yue2_styles import GENRES, RECIPES
    return web.json_response({"recipes": RECIPES, "genres": GENRES})


@PromptServer.instance.routes.get("/hx_toolbox/ace_music")
async def ace_music_data(request):
    """ACE 提示词数据：前端「ACE 风格描述 / 歌词」联动用，与 libs/ace_music_tags.py 同一数据源"""
    from .libs.ace_music_tags import (
        FAMILIES, RECIPES, SECTION_TAGS, STYLES_BY_FAMILY, section_notes_payload, style_display,
    )
    return web.json_response({
        "recipes": RECIPES,
        "families": FAMILIES,
        "styles_by_family": {
            family: [style_display(style) for style in styles]
            for family, styles in STYLES_BY_FAMILY.items()
        },
        "section_tags": list(SECTION_TAGS),
        "section_notes": section_notes_payload(),
    })



@PromptServer.instance.routes.post("/hx_toolbox/model_list")
async def get_model_list(request):
    """根据关键字返回过滤后的模型/CLIP/VAE/LoRA列表"""
    try:
        data = await request.json()
    except Exception:
        return web.json_response({"error": "Invalid JSON"})
    keyword = data.get("keyword", "")
    if not keyword:
        return web.json_response({"models": [], "clips": [], "vaes": [], "loras": []})
    return web.json_response({
        "models": sorted(set(_filter_by_keyword("diffusion_models", keyword) + _filter_by_keyword("unet_gguf", keyword))),
        "clips": sorted(set(_filter_by_keyword("text_encoders", keyword) + _filter_by_keyword("clip_gguf", keyword))),
        "vaes": _filter_by_keyword("vae", keyword),
        "loras": _filter_by_keyword("loras", keyword),
    })


# ── 「桓信的工作流」模板数据服务（清单 + 工作流 + 预览图 + 图标样式）──
try:
    from .hx_workflows import register_routes as _register_hx_workflow_routes
    _register_hx_workflow_routes()
except Exception as _hx_tpl_err:
    print(f"[HX_ToolBox] 工作流模板服务注册失败: {_hx_tpl_err}")


def print_success(msg):
    print(f"\033[92m{msg}\033[0m")  

def print_error(msg):
    print(f"\033[91m{msg}\033[0m")  

def print_warning(msg):
    print(f"\033[93m{msg}\033[0m")  

# 启动 banner 上的 HX 像素字
HX_LOGO = "\n".join([
    "     ██╗███████╗██╗",
    "     ██║╚══███╔╝██║",
    "     ██║  ███╔╝ ██║",
    "██   ██║ ███╔╝  ██║",
    "╚█████╔╝███████╗███████╗",
    " ╚════╝ ╚══════╝╚══════╝",
])

NODE_CLASS_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS = {}
WEB_DIRECTORY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")

try:
    from .nodes.hardware.nodes_vis import HX_VRAM_Calculator, HX_ChunkVisualization
    from .nodes.hardware.nodes_vram import XTX_Data_Radar, HX_VRAM_Cleanup
    from .nodes.video.nodes_video import HX_VideoParamsMaster, HX_ImageParamsMaster, HX_ImageParamsMasterMini, HX_MasterParameter, HX_VideoLoader, HX_VideoCombine
    from .nodes.core.nodes_blockswap import HX_UNetBlockSwap, HX_CheckpointBlockSwap 
    from .nodes.core.nodes_blockswap_sage import HX_Sage_BlockSwap
    from .nodes.core.nodes_wiring import HX_UNetNameBroadcaster, HX_CLIPNameBroadcaster
    from .nodes.hardware.nodes_memory_viz import HX_MemoryVisualization
    from .nodes.video.nodes_wan_vae import (HX_WanImageToVideo, HX_WanFirstLastFrameToVideo, HX_WanSoundImageToVideo, HX_WanFunControlToVideo, HX_WanVaceToVideo, HX_Wan22FunControlToVideo, HX_WanInfiniteTalkToVideo, HX_WanInfiniteTalkToVideo_Single, HX_WanInfiniteTalkToVideo_Dual, HX_WanFunInpaintToVideo, HX_WanCameraImageToVideo, HX_WanPhantomSubjectToVideo, HX_WanHuMoImageToVideo, HX_Wan22ImageToVideoLatent, HX_WanSoundImageToVideoExtend, HX_WanSCAILToVideo, HX_WanSCAILToVideoPro, HX_WanDancerVideo, HX_WanDanceSwitcher, HX_WanDancerCombo, HX_BerniniConditioning)
    from .nodes.core.nodes_batch import HX_BatchFolderLoader, HX_BatchFolderBatchLoader
    from .nodes.video.nodes_pipeline import HX_Wan_ParamBus, HX_Wan_RelayNode, HX_Wan_InfiniteRelayNode, HX_Video_Merger, HX_StoryboardSlicer,HX_WanAnimate_ParamBus,HX_WanAnimate_RelayNode, HX_WanInfiniteTalk_ParamBus, HX_WanInfiniteTalk_RelayNode, HX_Wan_InfiniteRelayNode_New, HX_WanAnimate_RelayNode_New, HX_WanInfiniteTalk_RelayNode_New, HX_WanSCAIL_ParamBus_New, HX_WanSCAIL_RelayNode_New, HX_WanInfiniteTalk_RelayNode_MultiRef, HX_WanInfiniteTalk_RelayNode_AllInOne
    from .nodes.video.nodes_ltx_streamer import HX_LTX23_InfiniteStreamer
    from .nodes.core.nodes_sageatt import HX_SageAttentionAccelerator
    from .nodes.video.nodes_wan import HX_WanCompileSettings, HX_WanAnimateToVideo

    from .nodes.core.nodes_label import HX_CanvasLabel
    from .nodes.audio.nodes_audio_slicer import HX_AudioSlicer, HX_AudioSlicerV1, HX_AudioSlicerV2, HX_AudioSlicerV3
    from .nodes.audio.nodes_audio_spectrum import HX_AudioSpectrumPro
    from .nodes.video.nodes_digital_human import HX_DigitalHumanParams_Single, HX_DigitalHumanParams_Dual
    from .nodes.llm.nodes_model_loader_gguf import HX_ModelLoaderV1_GGUF, HX_ModelLoaderV2_GGUF, HX_ModelLoaderV3_GGUF
    from .nodes.core.nodes_status_switch import HX_NodeStatusSwitch
    from .nodes.core.nodes_fast_toggle import HX_DisableGroups, HX_DisableNodes, HX_AnySwitch, HX_AnyIndexSwitch
    from .nodes.image.nodes_flux_encode import HX_FluxMultiImageEncode
    from .nodes.image.nodes_qwen_encode import HX_TextEncodeQwenImageEdit, HX_TextEncodeQwenImageEditPlus
    from .nodes.image.nodes_encode_tiled import HX_MiniMaxH3ImageConditioningTiled, HX_TextEncodeQwenImage21Tiled
    from .nodes.image.nodes_image_scale import HX_ImageScale, HX_ImageScalePixels
    from .nodes.image.nodes_shenbi import HX_ShenBi
    from .nodes.image.nodes_outpaint_board import HX_OutpaintBoard, HX_OutpaintMerge
    from .nodes.image.nodes_mask_add import HX_MaskAdd, HX_MaskMerge
    from .nodes.video.nodes_hailuo_video import HX_HailuoH3VideoParams
    from .nodes.core.nodes_list_dispatcher import HX_ListDispatcher
    from .nodes.core.nodes_batch_images import HX_BatchImages
    from .nodes.core.nodes_reference_any import HX_ReferenceAny
    from .nodes.image.nodes_segmentation import HX_HumanSegModelLoader, HX_HumanSegmentation

    # 注册视频转码端点（预览窗口实时缩放依赖）
    from .libs import hx_video_server
    from .nodes.core.nodes_vanilla_wrappers import (HX_KSampler, HX_KSamplerAdvanced,
                                          HX_SamplerCustom, HX_SamplerCustomAdvanced,
                                          HX_VAEDecode, HX_VAEDecodeTiled,
                                          HX_VAEDecodeTiledImage,
                                          HX_VAEEncode, HX_VAEEncodeTiled,
                                          HX_VAEEncodeTiledImage,
                                          HX_VAEEncodeForInpaint,
                                          _AliasVAEDecodeTemporal)
    from .nodes.core.nodes_string_merge import HX_StringMerge
    from .nodes.core.nodes_prompt_line import HX_PromptLine
    from .nodes.core.nodes_clip_text_edit import HX_CLIPTextEdit
    from .nodes.core.nodes_lora_loader import HX_TripleLoraLoader, HX_TripleLoraLoaderModelOnly
    from .nodes.core.nodes_msr import HX_MSR
    from .nodes.image.nodes_comic import HX_ComicPromptParser, HX_ComicTextRenderer, HX_AutoBubbleTextRenderer
    from .nodes.core.nodes_super import HX_BerniniPromptRouter, HX_K2StyleRouter

    # ── Llama 节点 (LLM/VLM) ──
    try:
        from .nodes.llm.nodes_llama import (
            HX_llamaModelLoader, HX_llamaModelLoaderPro, HX_llamaInstruct, HX_llamaParameters,
            HX_llamaUnloadModel, HX_llamaCleanStates,
            HX_llamaBBoxes2BBox, HX_llamaUnpackCodeBlock, HX_llamaPromptEnhancer,
            HX_llamaMiniMaxPreset, HX_llamaMiniMaxRef2vaPreset,
            HX_llamaStoryboardEnhancer, HX_llamaStoryboardInstruct,
            HX_llamaStoryboardProcessor, HX_llamaStoryboardProcessorPro,
            HX_RoleSceneDispatcher,
        )
        # ── 提示词增强反推（模型加载器 + 指令推理 + 提示词增强预设 + 推理参数 + LLM-API 设置 五合一）──
        from .nodes.llm.nodes_llama_prompt_reverse import HX_llamaPromptReverse
        _LLAMA_AVAILABLE = True
    except ImportError as e:
        print_warning(f"[HX-llama] llama-cpp-python 未安装, Llama/MiniMax 节点不可用: {e}")
        _LLAMA_AVAILABLE = False

    # ── 🖼️ 生图提示词预设Pro（生图提示词预设 + 提示词增强反推 融合）──
    try:
        from .nodes.image.nodes_image_prompt_preset_pro import HX_ImagePromptPresetPro
        _PRO_AVAILABLE = True
    except Exception as e:
        print_warning(f"[HX-BOX] 生图提示词预设Pro 未加载：{e}")
        _PRO_AVAILABLE = False

    # ── 🖼️ Qwen2.1提示词预设（生图提示词预设 + 官方 Load CLIP + 官方 Generate Text）──
    try:
        from .nodes.image.nodes_qwen_prompt_preset import HX_QwenPromptPreset
        _QWEN_AVAILABLE = True
    except Exception as e:
        print_warning(f"[HX-BOX] Qwen2.1提示词预设 未加载：{e}")
        _QWEN_AVAILABLE = False

    # ── 🎵 YuE2 音乐节点（风格提示 / 歌词 / 乐谱工作台 / 翻唱准备 / 转谱导入）──
    try:
        from .nodes.audio.nodes_yue2_style import HX_YuE2StylePrompt
        from .nodes.audio.nodes_yue2_lyrics import HX_YuE2Lyrics
        from .nodes.audio.nodes_yue2_score import HX_YuE2ScoreWorkbench, HX_YuE2CoverPrep
        from .nodes.audio.nodes_yue2_transcription import HX_YuE2Transcription
        _YUE2_AVAILABLE = True
    except Exception as e:
        print_warning(f"[HX-BOX] YuE2 音乐节点 未加载：{e}")
        _YUE2_AVAILABLE = False

    # ── 🎵 ACE Music Flash 节点（风格描述 / 歌词 / 计划 / 范例 / 预检）──
    try:
        from .nodes.audio.nodes_ace_caption import HX_AceCaption
        from .nodes.audio.nodes_ace_lyrics import HX_AceLyrics
        from .nodes.audio.nodes_ace_plan import HX_AcePlan
        from .nodes.audio.nodes_ace_check import HX_AceCheck
        from .nodes.audio.nodes_ace_examples import HX_AceExample
        _ACE_AVAILABLE = True
    except Exception as e:
        print_warning(f"[HX-BOX] ACE Music Flash 节点 未加载：{e}")
        _ACE_AVAILABLE = False

    # ── CosyVoice3 音频节点 ──
    from .nodes.cosyvoice3.nodes.model_loader import HX_CosyVoice3_ModelLoader
    from .nodes.cosyvoice3.nodes.zero_shot import HX_CosyVoice3_ZeroShot
    from .nodes.cosyvoice3.nodes.cross_lingual import HX_CosyVoice3_CrossLingual
    from .nodes.cosyvoice3.nodes.voice_conversion import HX_CosyVoice3_VoiceConversion
    from .nodes.cosyvoice3.nodes.audio_crop import HX_CosyVoice3_AudioCrop
    from .nodes.cosyvoice3.nodes.dialog import HX_CosyVoice3_Dialog
    from .nodes.cosyvoice3.nodes.instruct2 import HX_CosyVoice3_Instruct2
    from .nodes.cosyvoice3.nodes.save_speaker import HX_CosyVoice3_SaveSpeaker
    from .nodes.cosyvoice3.nodes.speaker_clone import HX_CosyVoice3_SpeakerClone
    from .nodes.cosyvoice3.nodes.speaker_instruct2 import HX_CosyVoice3_SpeakerInstruct2

    # ── 🎬 保存视频（Create Video + Save Video 二合一，依赖新版 V3 API）──
    try:
        from .nodes.video.nodes_save_video import HX_SaveVideo
        _SAVE_VIDEO_AVAILABLE = True
    except Exception as e:
        print_warning(f"[HX-BOX] 保存视频节点 未加载：{e}")
        _SAVE_VIDEO_AVAILABLE = False

    # ── 🎬 加载视频（Load Video + Get Video Components 二合一，依赖新版 V3 API）──
    try:
        from .nodes.video.nodes_load_video import HX_LoadVideo
        _LOAD_VIDEO_AVAILABLE = True
    except Exception as e:
        print_warning(f"[HX-BOX] 加载视频节点 未加载：{e}")
        _LOAD_VIDEO_AVAILABLE = False

    # ── 🎬 视频批量切片（Trim Video 的批量版，依赖新版 V3 API）──
    try:
        from .nodes.video.nodes_batch_video_slicer import HX_BatchVideoSlice
        _BATCH_VIDEO_SLICE_AVAILABLE = True
    except Exception as e:
        print_warning(f"[HX-BOX] 视频批量切片节点 未加载：{e}")
        _BATCH_VIDEO_SLICE_AVAILABLE = False

    # ── 🎬 视频批量保存（逐段解码 + 编码 + 存盘，防 OOM，依赖新版 V3 API）──
    try:
        from .nodes.video.nodes_batch_save_video import HX_BatchSaveVideo
        _BATCH_SAVE_VIDEO_AVAILABLE = True
    except Exception as e:
        print_warning(f"[HX-BOX] 视频批量保存节点 未加载：{e}")
        _BATCH_SAVE_VIDEO_AVAILABLE = False

    # ── 🎬 视频批量拼接（无损拼接分段视频，依赖新版 V3 API）──
    try:
        from .nodes.video.nodes_batch_video_merge import HX_BatchVideoMerge
        _BATCH_VIDEO_MERGE_AVAILABLE = True
    except Exception as e:
        print_warning(f"[HX-BOX] 视频批量拼接节点 未加载：{e}")
        _BATCH_VIDEO_MERGE_AVAILABLE = False

    # ── 🎬 长视频逐段放大保存（单节点内循环，内存只占 1 段）──
    try:
        from .nodes.video.nodes_long_video_vsr import HX_LongVideoVSRUpscale
        _LONG_VIDEO_VSR_AVAILABLE = True
    except Exception as e:
        print_warning(f"[HX-BOX] 长视频逐段放大保存节点 未加载：{e}")
        _LONG_VIDEO_VSR_AVAILABLE = False

    # ── 生图提示词预设（提示词 + 空latent 一体化）──
    from .nodes.image.nodes_image_prompt_preset import HX_ImagePromptPreset

    # ── 文生图提示词预设（纯提示词版：去掉所有 latent 参数与空latent 端口）──
    from .nodes.image.nodes_image_prompt_only import HX_Text2ImagePromptPreset

    # ── 生图预设（生图提示词预设 + 姿态参考图 / 穿搭参考图）──
    # 同时 import hx_gallery → 注册 /hx_toolbox/gallery/* 端点（图库绑定、素材清单、图片读取）
    try:
        from .libs import hx_gallery  # noqa: F401
        from .nodes.image.nodes_image_preset import HX_ImagePreset
        _IMAGE_PRESET_AVAILABLE = True
    except Exception as e:
        print_warning(f"[HX-BOX] 生图预设节点 未加载：{e}")
        _IMAGE_PRESET_AVAILABLE = False

    # ── 播放声音（复刻 pysssss PlaySound，自带音频资源）──
    from .nodes.audio.nodes_play_sound import HX_PlaySound

    # ── 🎞️ MiniMax 分镜生成（独立节点 + 批量图片解包）──
    try:
        from .shot_gen.nodes_shot_gen import HX_ShotGen
        from .shot_gen.nodes_batch_images import HX_BatchImagesUnpack
        from .shot_gen import routes as _hx_shot_routes
        _hx_shot_routes.register_routes()
        _SHOT_GEN_AVAILABLE = True
    except Exception as e:
        print_warning(f"[HX-BOX] 分镜生成节点 未加载：{e}")
        _SHOT_GEN_AVAILABLE = False

    NODE_CLASS_MAPPINGS = { 
        "HX_VRAM_Calculator": HX_VRAM_Calculator,
        "HX_ChunkVisualization": HX_ChunkVisualization,
        "XTX_Data_Radar": XTX_Data_Radar,
        "HX_VRAM_Cleanup": HX_VRAM_Cleanup,
        "HX_VideoParamsMaster": HX_VideoParamsMaster,
        "HX_ImageParamsMaster": HX_ImageParamsMaster,
        "HX_ImageParamsMasterMini": HX_ImageParamsMasterMini, 
        "HX_ShenBi": HX_ShenBi,
        "HX_OutpaintBoard": HX_OutpaintBoard,
        "HX_OutpaintMerge": HX_OutpaintMerge,
        "HX_MaskAdd": HX_MaskAdd,
        "HX_MaskMerge": HX_MaskMerge,
        "HX_ImagePromptPreset": HX_ImagePromptPreset,
        "HX_Text2ImagePromptPreset": HX_Text2ImagePromptPreset,
        "HX_PlaySound": HX_PlaySound,
        "HX_MasterParameter": HX_MasterParameter,
        "HX_VideoLoader": HX_VideoLoader,
        "HX_VideoCombine": HX_VideoCombine,
        "HX_UNetBlockSwap": HX_UNetBlockSwap,
        "HX_CheckpointBlockSwap": HX_CheckpointBlockSwap,
        "HX_Sage_BlockSwap": HX_Sage_BlockSwap,
        "HX_UNetNameBroadcaster": HX_UNetNameBroadcaster,
        "HX_CLIPNameBroadcaster": HX_CLIPNameBroadcaster,
        "HX_MemoryVisualization": HX_MemoryVisualization,
        "HX_WanImageToVideo": HX_WanImageToVideo,
        "HX_WanFirstLastFrameToVideo": HX_WanFirstLastFrameToVideo,
        "HX_WanFunControlToVideo": HX_WanFunControlToVideo,
        "HX_WanVaceToVideo": HX_WanVaceToVideo,
        "HX_Wan22FunControlToVideo": HX_Wan22FunControlToVideo,
        "HX_WanSoundImageToVideo": HX_WanSoundImageToVideo,
        "HX_WanInfiniteTalkToVideo": HX_WanInfiniteTalkToVideo,
        "HX_WanInfiniteTalkToVideo_Single": HX_WanInfiniteTalkToVideo_Single,
        "HX_WanInfiniteTalkToVideo_Dual": HX_WanInfiniteTalkToVideo_Dual,
                "HX_WanFunInpaintToVideo": HX_WanFunInpaintToVideo,
        "HX_WanCameraImageToVideo": HX_WanCameraImageToVideo,
        "HX_WanPhantomSubjectToVideo": HX_WanPhantomSubjectToVideo,
        "HX_WanHuMoImageToVideo": HX_WanHuMoImageToVideo,
        "HX_Wan22ImageToVideoLatent": HX_Wan22ImageToVideoLatent,
        "HX_WanSoundImageToVideoExtend": HX_WanSoundImageToVideoExtend,
        "HX_WanSCAILToVideo": HX_WanSCAILToVideo,
        "HX_WanSCAILToVideoPro": HX_WanSCAILToVideoPro,
        "HX_WanDancerVideo": HX_WanDancerVideo,
        "HX_WanDanceSwitcher": HX_WanDanceSwitcher,
        "HX_WanDancerCombo": HX_WanDancerCombo,
        "HX_BerniniConditioning": HX_BerniniConditioning,
        "HX_BatchFolderLoader": HX_BatchFolderLoader,
        "HX_BatchFolderBatchLoader": HX_BatchFolderBatchLoader,
        "HX_Wan_ParamBus": HX_Wan_ParamBus,
        "HX_Wan_RelayNode": HX_Wan_RelayNode,
        "HX_Wan_InfiniteRelayNode": HX_Wan_InfiniteRelayNode,
        "HX_Video_Merger": HX_Video_Merger,
        "HX_StoryboardSlicer": HX_StoryboardSlicer,
        "HX_SageAttentionAccelerator": HX_SageAttentionAccelerator,
        # ── 借尸还魂：旧 ROCm 节点 ID → 别名类（兼容旧参数名） ──
        # ── 新原版优化节点 ──
        "HX_KSampler": HX_KSampler,
        "HX_KSamplerAdvanced": HX_KSamplerAdvanced,
        "HX_SamplerCustom": HX_SamplerCustom,
        "HX_SamplerCustomAdvanced": HX_SamplerCustomAdvanced,
        "HX_VAEDecode": HX_VAEDecode,
        "HX_VAEDecodeTiled": HX_VAEDecodeTiled,
        "HX_VAEDecodeTiledImage": HX_VAEDecodeTiledImage,
        "HX_VAEEncode": HX_VAEEncode,
        "HX_VAEEncodeTiled": HX_VAEEncodeTiled,
        "HX_VAEEncodeTiledImage": HX_VAEEncodeTiledImage,
        "HX_VAEEncodeForInpaint": HX_VAEEncodeForInpaint,
        "HX_WanCompileSettings": HX_WanCompileSettings,
        "HX_WanAnimateToVideo": HX_WanAnimateToVideo,
        "HX_WanAnimate_ParamBus": HX_WanAnimate_ParamBus,
        "HX_WanAnimate_RelayNode": HX_WanAnimate_RelayNode,
        "HX_WanInfiniteTalk_ParamBus": HX_WanInfiniteTalk_ParamBus,
        "HX_WanInfiniteTalk_RelayNode": HX_WanInfiniteTalk_RelayNode,
        "HX_Wan_InfiniteRelayNode_New": HX_Wan_InfiniteRelayNode_New,
        "HX_WanAnimate_RelayNode_New": HX_WanAnimate_RelayNode_New,
        "HX_WanInfiniteTalk_RelayNode_New": HX_WanInfiniteTalk_RelayNode_New,
        "HX_WanSCAIL_ParamBus_New": HX_WanSCAIL_ParamBus_New,
        "HX_WanSCAIL_RelayNode_New": HX_WanSCAIL_RelayNode_New,
        "HX_WanInfiniteTalk_RelayNode_MultiRef": HX_WanInfiniteTalk_RelayNode_MultiRef,
        "HX_WanInfiniteTalk_RelayNode_AllInOne": HX_WanInfiniteTalk_RelayNode_AllInOne,
        "HX_LTX23_InfiniteStreamer": HX_LTX23_InfiniteStreamer,
        "HX_NodeStatusSwitch": HX_NodeStatusSwitch,
        "HX_DisableGroups": HX_DisableGroups,
        "HX_DisableNodes": HX_DisableNodes,
        "HX_AnySwitch": HX_AnySwitch,
        "HX_AnyIndexSwitch": HX_AnyIndexSwitch,
        "HX_FluxMultiImageEncode": HX_FluxMultiImageEncode,
        "HX_TextEncodeQwenImageEdit": HX_TextEncodeQwenImageEdit,
        "HX_TextEncodeQwenImageEditPlus": HX_TextEncodeQwenImageEditPlus,
        "HX_MiniMaxH3ImageConditioningTiled": HX_MiniMaxH3ImageConditioningTiled,
        "HX_TextEncodeQwenImage21Tiled": HX_TextEncodeQwenImage21Tiled,
        "HX_ImageScale": HX_ImageScale,
        "HX_ImageScalePixels": HX_ImageScalePixels,
        "HX_HailuoH3VideoParams": HX_HailuoH3VideoParams,
        "HX_ListDispatcher": HX_ListDispatcher,
        "HX_BatchImages": HX_BatchImages,
        "HX_ReferenceAny": HX_ReferenceAny,
        "HX_HumanSegmentation": HX_HumanSegmentation,
        "HX_HumanSegModelLoader": HX_HumanSegModelLoader,
        "HX_CanvasLabel": HX_CanvasLabel,
        "HX_AudioSlicer": HX_AudioSlicer,
        "HX_AudioSlicerV1": HX_AudioSlicerV1,
        "HX_AudioSlicerV2": HX_AudioSlicerV2,
        "HX_AudioSlicerV3": HX_AudioSlicerV3,
        "HX_AudioSpectrumPro": HX_AudioSpectrumPro,
        "HX_DigitalHumanParams_Single": HX_DigitalHumanParams_Single,
        "HX_DigitalHumanParams_Dual": HX_DigitalHumanParams_Dual,
        "HX_ModelLoaderV1_GGUF": HX_ModelLoaderV1_GGUF,
        "HX_ModelLoaderV2_GGUF": HX_ModelLoaderV2_GGUF,
        "HX_ModelLoaderV3_GGUF": HX_ModelLoaderV3_GGUF,
        "HX_StringMerge": HX_StringMerge,
        "HX_PromptLine": HX_PromptLine,
        "HX_CLIPTextEdit": HX_CLIPTextEdit,
        "HX_TripleLoraLoader": HX_TripleLoraLoader,
        "HX_TripleLoraLoaderModelOnly": HX_TripleLoraLoaderModelOnly,
        "HX_MSR": HX_MSR,
        "HX_ComicPromptParser": HX_ComicPromptParser,
        "HX_ComicTextRenderer": HX_ComicTextRenderer,
        "HX_AutoBubbleTextRenderer": HX_AutoBubbleTextRenderer,
        "HX_BerniniPromptRouter": HX_BerniniPromptRouter,
        "HX_K2StyleRouter": HX_K2StyleRouter,
        # ── CosyVoice3 音频节点 ──
        "HX_CosyVoice3_ModelLoader": HX_CosyVoice3_ModelLoader,
        "HX_CosyVoice3_ZeroShot": HX_CosyVoice3_ZeroShot,
        "HX_CosyVoice3_CrossLingual": HX_CosyVoice3_CrossLingual,
        "HX_CosyVoice3_VoiceConversion": HX_CosyVoice3_VoiceConversion,
        "HX_CosyVoice3_AudioCrop": HX_CosyVoice3_AudioCrop,
        "HX_CosyVoice3_Dialog": HX_CosyVoice3_Dialog,
        "HX_CosyVoice3_Instruct2": HX_CosyVoice3_Instruct2,
        "HX_CosyVoice3_SaveSpeaker": HX_CosyVoice3_SaveSpeaker,
        "HX_CosyVoice3_SpeakerClone": HX_CosyVoice3_SpeakerClone,
        "HX_CosyVoice3_SpeakerInstruct2": HX_CosyVoice3_SpeakerInstruct2,
    }

    # ── 🖼️ 生图预设（生图提示词预设 + 姿态/穿搭参考图）──
    if _IMAGE_PRESET_AVAILABLE:
        NODE_CLASS_MAPPINGS.update({
            "HX_ImagePreset": HX_ImagePreset,
        })

    # ── 🎬 保存视频 ──
    if _SAVE_VIDEO_AVAILABLE:
        NODE_CLASS_MAPPINGS.update({
            "HX_SaveVideo": HX_SaveVideo,
        })

    # ── 🎬 加载视频 ──
    if _LOAD_VIDEO_AVAILABLE:
        NODE_CLASS_MAPPINGS.update({
            "HX_LoadVideo": HX_LoadVideo,
        })

    # ── 🎬 视频批量切片 ──
    if _BATCH_VIDEO_SLICE_AVAILABLE:
        NODE_CLASS_MAPPINGS.update({
            "HX_BatchVideoSlice": HX_BatchVideoSlice,
        })

    # ── 🎬 视频批量保存 ──
    if _BATCH_SAVE_VIDEO_AVAILABLE:
        NODE_CLASS_MAPPINGS.update({
            "HX_BatchSaveVideo": HX_BatchSaveVideo,
        })

    # ── 🎬 视频批量拼接 ──
    if _BATCH_VIDEO_MERGE_AVAILABLE:
        NODE_CLASS_MAPPINGS.update({
            "HX_BatchVideoMerge": HX_BatchVideoMerge,
        })

    # ── 🎬 长视频逐段放大保存 ──
    if _LONG_VIDEO_VSR_AVAILABLE:
        NODE_CLASS_MAPPINGS.update({
            "HX_LongVideoVSRUpscale": HX_LongVideoVSRUpscale,
        })

    # ── 条件注册 Llama 节点 ──
    if _LLAMA_AVAILABLE:
        NODE_CLASS_MAPPINGS.update({
            "HX_llamaModelLoader": HX_llamaModelLoader,
            "HX_llamaModelLoaderPro": HX_llamaModelLoaderPro,
            "HX_llamaInstruct": HX_llamaInstruct,
            "HX_llamaParameters": HX_llamaParameters,
            "HX_llamaUnloadModel": HX_llamaUnloadModel,
            "HX_llamaCleanStates": HX_llamaCleanStates,
            "HX_llamaBBoxes2BBox": HX_llamaBBoxes2BBox,
            "HX_llamaUnpackCodeBlock": HX_llamaUnpackCodeBlock,
            "HX_llamaPromptEnhancer": HX_llamaPromptEnhancer,
            "HX_llamaMiniMaxPreset": HX_llamaMiniMaxPreset,
            "HX_llamaMiniMaxRef2va": HX_llamaMiniMaxRef2vaPreset,
            "HX_llamaStoryboardEnhancer": HX_llamaStoryboardEnhancer,
            "HX_llamaStoryboardInstruct": HX_llamaStoryboardInstruct,
            "HX_llamaStoryboardProcessor": HX_llamaStoryboardProcessor,
            "HX_llamaStoryboardProcessorPro": HX_llamaStoryboardProcessorPro,
            "HX_RoleSceneDispatcher": HX_RoleSceneDispatcher,
            "HX_llamaPromptReverse": HX_llamaPromptReverse,
        })

    # ── 生图提示词预设Pro ──
    if _PRO_AVAILABLE:
        NODE_CLASS_MAPPINGS.update({
            "HX_ImagePromptPresetPro": HX_ImagePromptPresetPro,
        })

    # ── Qwen2.1提示词预设 ──
    if _QWEN_AVAILABLE:
        NODE_CLASS_MAPPINGS.update({
            "HX_QwenPromptPreset": HX_QwenPromptPreset,
        })

    # ── 🎵 YuE2 音乐节点 ──
    if _YUE2_AVAILABLE:
        NODE_CLASS_MAPPINGS.update({
            "HX_YuE2StylePrompt": HX_YuE2StylePrompt,
            "HX_YuE2Lyrics": HX_YuE2Lyrics,
            "HX_YuE2ScoreWorkbench": HX_YuE2ScoreWorkbench,
            "HX_YuE2CoverPrep": HX_YuE2CoverPrep,
            "HX_YuE2Transcription": HX_YuE2Transcription,
        })

    # ── 🎵 ACE Music Flash 节点 ──
    if _ACE_AVAILABLE:
        NODE_CLASS_MAPPINGS.update({
            "HX_AceCaption": HX_AceCaption,
            "HX_AceLyrics": HX_AceLyrics,
            "HX_AcePlan": HX_AcePlan,
            "HX_AceCheck": HX_AceCheck,
            "HX_AceExample": HX_AceExample,
        })

    # ── 🎞️ MiniMax 分镜生成 ──
    if _SHOT_GEN_AVAILABLE:
        NODE_CLASS_MAPPINGS.update({
            "HX_ShotGen": HX_ShotGen,
            "HX_BatchImagesUnpack": HX_BatchImagesUnpack,
        })

    NODE_DISPLAY_NAME_MAPPINGS = { 
        "HX_VRAM_Calculator": "HX-BOX - VRAM Calculator",
        "HX_ChunkVisualization": "HX-BOX - Chunk Visualization",
        "XTX_Data_Radar": "HX-BOX - Data Radar",
        "HX_VRAM_Cleanup": "HX-BOX - 🧹 占用清理",
        "HX_VideoParamsMaster": "HX-BOX - Video Params Master", 
        "HX_ImageParamsMaster": "HX-BOX - Image Params Master",
        "HX_ImageParamsMasterMini": "HX-BOX - Image Params Master Mini",
        "HX_ShenBi": "HX-BOX - 🖌️ ShenBi Brush",
        "HX_OutpaintBoard": "HX-BOX - 🖼️ 外补画板",
        "HX_OutpaintMerge": "HX-BOX - 🖼️ 外补融合",
        "HX_MaskAdd": "HX-BOX - 🖼️ 遮罩添加",
        "HX_MaskMerge": "HX-BOX - 🖼️ 遮罩融合",
        "HX_ImagePromptPreset": "HX-BOX - 🖼️ 文生图提示词预设 Pro",
        "HX_Text2ImagePromptPreset": "HX-BOX - 🖼️ 文生图提示词预设",
        "HX_ImagePreset": "HX-BOX - 🖼️ 图像编辑预设",
        "HX_PlaySound": "HX-BOX - 🔊 播放声音",
        "HX_MasterParameter": "HX-BOX - Master Parameter",
        "HX_VideoLoader": "HX-BOX - 🎬 视频加载器（修复预览BUG）",
        "HX_VideoCombine": "HX-BOX - 🎬 视频拼接输出",
        "HX_UNetBlockSwap": "HX-BOX - UNet Block Swap",
        "HX_CheckpointBlockSwap": "HX-BOX - Checkpoint Block Swap",
        "HX_Sage_BlockSwap": "HX-BOX - Acceleration + BlockSwap Duo",
        "HX_UNetNameBroadcaster": "HX-BOX - UNet Name Broadcaster",
        "HX_CLIPNameBroadcaster": "HX-BOX - CLIP Name Broadcaster",
        "HX_MemoryVisualization": "HX 📊 硬件监控面板 (Memory Visualization)",
        "HX_WanImageToVideo": "HX-BOX - Wan Image2Video",
        "HX_WanFirstLastFrameToVideo": "HX-BOX - Wan First/Last Frame2Video",
        "HX_BatchFolderLoader": "HX-BOX - 📂 图片序列加载",
        "HX_BatchFolderBatchLoader": "HX-BOX - 📂 图片批量加载",
        "HX_Wan_ParamBus": "HX-BOX - Wan Param Bus",
        "HX_Wan_RelayNode": "HX-BOX - Wan Relay Node",
        "HX_Wan_InfiniteRelayNode": "HX-BOX - Wan Infinite Relay Node",
        "HX_Video_Merger": "HX-BOX - Video Merger",
        "HX_StoryboardSlicer": "HX-BOX - Storyboard Slicer",
        "HX_SageAttentionAccelerator": "HX-BOX - Acceleration Mode Selector",
        # ── 借尸还魂：旧节点名 + 新的优化版显示名 ──
        # ── 新优化版节点 ──
        "HX_KSampler": "HX-BOX - 采样器（原版优化）",
        "HX_KSamplerAdvanced": "HX-BOX - 高级采样器（原版优化）",
        "HX_SamplerCustom": "HX-BOX - 自定义采样器（原版优化）",
        "HX_SamplerCustomAdvanced": "HX-BOX - 自定义高级采样器（原版优化）",
        "HX_VAEDecode": "HX-BOX - VAE解码（原版优化）",
        "HX_VAEDecodeTiled": "HX-BOX - VAE分块解码（原版优化）",
        "HX_VAEDecodeTiledImage": "HX-BOX - VAE分块解码·图片（原版优化）",
        "HX_VAEEncode": "HX-BOX - VAE编码（原版优化）",
        "HX_VAEEncodeTiled": "HX-BOX - VAE分块编码（原版优化）",
        "HX_VAEEncodeTiledImage": "HX-BOX - VAE分块编码·图片（原版优化）",
        "HX_VAEEncodeForInpaint": "HX-BOX - VAE修补编码（原版优化）",
        "HX_WanCompileSettings": "HX-BOX - ⚡ Wan 编译设置",
        "HX_WanAnimateToVideo": "HX-BOX - 🎬 Wan 动画转视频",
        "HX_WanAnimate_ParamBus": "HX-BOX - 🎬 Animate 动作迁移总线",
        "HX_WanAnimate_RelayNode": "HX-BOX - 🏃‍♀️ Animate 无限接力点",
        "HX_WanInfiniteTalk_ParamBus": "HX-BOX - 🎵 InfiniteTalk 无限对口型总线",
        "HX_WanInfiniteTalk_RelayNode": "HX-BOX - 🏃 InfiniteTalk 无限对口型接力点",
        "HX_Wan_InfiniteRelayNode_New": "HX-BOX - 🆕 Wan 无限接力点 (New)",
        "HX_WanAnimate_RelayNode_New": "HX-BOX - 🆕 Animate 无限接力点 (New)",
        "HX_WanInfiniteTalk_RelayNode_New": "HX-BOX - 🆕 InfiniteTalk 无限接力点 (New)",
        "HX_WanSCAIL_ParamBus_New": "HX-BOX - 🆕 SCAIL 总线 (New)",
        "HX_WanSCAIL_RelayNode_New": "HX-BOX - 🆕 SCAIL 无限接力点 (New)",
        "HX_WanInfiniteTalk_RelayNode_MultiRef": "HX-BOX - 🆕 InfiniteTalk 无限接力点 (多图)",
        "HX_WanInfiniteTalk_RelayNode_AllInOne": "HX-BOX - 🆕 InfiniteTalk 无限接力点 (全能)",
        "HX_LTX23_InfiniteStreamer": "HX-BOX - 🔄 LTX2.3 数字人无限时长对口型",
        "HX_NodeStatusSwitch": "HX-BOX - ⚡ 节点状态开关",
        "HX_DisableGroups": "HX-BOX - 🚫 禁用分组",
        "HX_DisableNodes": "HX-BOX - 🚫 禁用节点",
        "HX_AnySwitch": "HX-BOX - 🔀 切换任意",
        "HX_AnyIndexSwitch": "HX-BOX - 🔢 切换编号",
        "HX_FluxMultiImageEncode": "HX-BOX - 🖼️ FLUX多图编码",
        "HX_TextEncodeQwenImageEdit": "HX-BOX - 📝 Qwen图像编辑编码",
        "HX_TextEncodeQwenImageEditPlus": "HX-BOX - 📝 Qwen图像编辑编码Plus",
        "HX_MiniMaxH3ImageConditioningTiled": "HX-BOX - 🖼️ MiniMax H3 图像条件化（分块）",
        "HX_TextEncodeQwenImage21Tiled": "HX-BOX - 📝 文本编码 Qwen Image 2.1（分块）",
        "HX_ImageScale": "HX-BOX - 📐 批量缩放图像",
        "HX_ImageScalePixels": "HX-BOX - 📐 批量缩放图像（像素）",
        "HX_HailuoH3VideoParams": "HX-BOX - 🌊 海螺H3视频参数",
        "HX_ListDispatcher": "HX-BOX - 📋 列表分发",
        "HX_BatchImages": "HX-BOX - 🖼️ 批量图像",

        "HX_ReferenceAny": "HX-BOX - 🔗 引用任意",
        "HX_HumanSegmentation": "HX-BOX - ✂️ 人物分割 (DirectML/ROCm)",
        "HX_HumanSegModelLoader": "HX-BOX - 📥 人物分割模型加载",
        "HX_CanvasLabel": "HX-BOX - 🏷️ Canvas Label (文字标签)",
        "HX_AudioSlicer": "HX-BOX - 🎵 音频切片（基础）",
        "HX_AudioSlicerV1": "HX-BOX - 🎵 音频切片V1（单人）",
        "HX_AudioSlicerV2": "HX-BOX - 🎵 音频切片V2（双人）",
        "HX_AudioSlicerV3": "HX-BOX - 🎵 音频切片V3（高级）",
        "HX_AudioSpectrumPro": "HX-BOX - 🎵 音频频谱（多模式）",
        "HX_DigitalHumanParams_Single": "HX-BOX - 🤖 数字人参数调节（单人）",
        "HX_DigitalHumanParams_Dual": "HX-BOX - 🤖 数字人参数调节（双人）",
        "HX_ModelLoaderV1_GGUF": "HX-BOX - 📦 模型加载大全V1 (GGUF)",
        "HX_ModelLoaderV2_GGUF": "HX-BOX - 📦 模型加载大全V2 (GGUF)",
        "HX_ModelLoaderV3_GGUF": "HX-BOX - 📦 模型加载大全V3 (GGUF)",
        "HX_WanInfiniteTalkToVideo": "HX-BOX - 🎵 语音转视频分块",
        "HX_WanInfiniteTalkToVideo_Single": "HX-BOX - 🎵 语音转视频分块（单人）",
        "HX_WanInfiniteTalkToVideo_Dual": "HX-BOX - 🎵 语音转视频分块（双人）",
        "HX_StringMerge": "HX-BOX - 📝 字符串合并",
        "HX_PromptLine": "HX-BOX - 📝 提示词多行",
        "HX_CLIPTextEdit": "HX-BOX - 📝 CLIP 文本编辑",
        "HX_TripleLoraLoader": "HX-BOX - 🔗 三连 LoRA 加载",
        "HX_TripleLoraLoaderModelOnly": "HX-BOX - 🔗 三连 LoRA 加载（仅模型）",
        "HX_MSR": "HX-BOX - 🎞️ MSR 多图合成帧序列",
        "HX_ComicPromptParser": "HX-BOX - 📝 漫画提示词智能解析",
        "HX_ComicTextRenderer": "HX-BOX - 💬 漫画文字渲染 (精确坐标)",
        "HX_AutoBubbleTextRenderer": "HX-BOX - 🤖 漫画文字渲染 (全自动带涂改液)",
        "HX_BerniniConditioning": "HX-BOX - 🎨 Bernini 条件注入（VAE分块）",
        "HX_BerniniPromptRouter": "HX-BOX - 🧠 Bernini 提示词路由（超级节点）",
        "HX_K2StyleRouter": "HX-BOX - 🎨 K2 风格切换路由（超级节点）",
        # ── CosyVoice3 音频节点 ──
        "HX_CosyVoice3_ModelLoader": "HX-BOX - 🔊 CosyVoice3 模型加载",
        "HX_CosyVoice3_ZeroShot": "HX-BOX - 🎤 CosyVoice3 零样本克隆",
        "HX_CosyVoice3_CrossLingual": "HX-BOX - 🌐 CosyVoice3 跨语言合成",
        "HX_CosyVoice3_VoiceConversion": "HX-BOX - 🔄 CosyVoice3 语音转换",
        "HX_CosyVoice3_AudioCrop": "HX-BOX - ✂️ CosyVoice3 音频裁剪",
        "HX_CosyVoice3_Dialog": "HX-BOX - 💬 CosyVoice3 多人对话",
        "HX_CosyVoice3_Instruct2": "HX-BOX - 🎭 CosyVoice3 指令控制",
        "HX_CosyVoice3_SaveSpeaker": "HX-BOX - 💾 CosyVoice3 保存说话人",
        "HX_CosyVoice3_SpeakerClone": "HX-BOX - 🗣️ CosyVoice3 说话人克隆",
        "HX_CosyVoice3_SpeakerInstruct2": "HX-BOX - 🎭 CosyVoice3 说话人指令",
    }

    # ── 🎬 保存视频 显示名 ──
    if _SAVE_VIDEO_AVAILABLE:
        NODE_DISPLAY_NAME_MAPPINGS.update({
            "HX_SaveVideo": "HX-BOX - 🎬 保存视频",
        })

    # ── 🎬 加载视频 显示名 ──
    if _LOAD_VIDEO_AVAILABLE:
        NODE_DISPLAY_NAME_MAPPINGS.update({
            "HX_LoadVideo": "HX-BOX - 🎬 加载视频",
        })

    # ── 🎬 视频批量切片 显示名 ──
    if _BATCH_VIDEO_SLICE_AVAILABLE:
        NODE_DISPLAY_NAME_MAPPINGS.update({
            "HX_BatchVideoSlice": "HX-BOX - 🎬 视频批量切片",
        })

    # ── 🎬 视频批量保存 显示名 ──
    if _BATCH_SAVE_VIDEO_AVAILABLE:
        NODE_DISPLAY_NAME_MAPPINGS.update({
            "HX_BatchSaveVideo": "HX-BOX - 🎬 视频批量保存",
        })

    # ── 🎬 视频批量拼接 显示名 ──
    if _BATCH_VIDEO_MERGE_AVAILABLE:
        NODE_DISPLAY_NAME_MAPPINGS.update({
            "HX_BatchVideoMerge": "HX-BOX - 🎬 视频批量拼接",
        })

    # ── 🎬 长视频逐段放大保存 显示名 ──
    if _LONG_VIDEO_VSR_AVAILABLE:
        NODE_DISPLAY_NAME_MAPPINGS.update({
            "HX_LongVideoVSRUpscale": "HX-BOX - 🎬 长视频逐段放大保存（RelayVSR）",
        })

    # ── 条件注册 Llama 显示名 ──
    if _LLAMA_AVAILABLE:
        NODE_DISPLAY_NAME_MAPPINGS.update({
            "HX_llamaModelLoader": "HX-llama - 📦 模型加载器",
            "HX_llamaModelLoaderPro": "HX-llama - 🚀 模型加载Pro",
            "HX_llamaInstruct": "HX-llama - 💬 指令推理",
            "HX_llamaParameters": "HX-llama - ⚙️ 推理参数",
            "HX_llamaUnloadModel": "HX-llama - 🗑️ 卸载模型",
            "HX_llamaCleanStates": "HX-llama - 🧹 清理状态",
            "HX_llamaBBoxes2BBox": "HX-llama - 🔍 BBoxes取BBox",
            "HX_llamaUnpackCodeBlock": "HX-llama - 📝 解包代码块",
            "HX_llamaPromptEnhancer": "HX-llama - ✨ 提示词增强预设",
            "HX_llamaMiniMaxPreset": "HX-llama - ✨ MiniMax-fl2va提示词预设",
            "HX_llamaMiniMaxRef2va": "HX-llama - ✨ MiniMax-ref2va提示词预设",
            "HX_llamaStoryboardEnhancer": "HX-llama - ✨ 分镜增强预设",
            "HX_llamaStoryboardInstruct": "HX-llama - 💬 分镜推理",
            "HX_llamaStoryboardProcessor": "HX-llama - 🎞️ 分镜词处理器",
            "HX_llamaStoryboardProcessorPro": "HX-llama - 🎞️ 分镜词处理器Pro",
            "HX_RoleSceneDispatcher": "HX-llama - 🎬 角色场景调度器",
            "HX_llamaPromptReverse": "HX-llama - ✨ 提示词增强反推",
        })

    # ── 文生图提示词预设（LLM） 显示名 ──
    if _PRO_AVAILABLE:
        NODE_DISPLAY_NAME_MAPPINGS.update({
            "HX_ImagePromptPresetPro": "HX-BOX - 🖼️ 文生图提示词预设（LLM）",
        })

    # ── 文生图提示词预设（CLIP） 显示名 ──
    if _QWEN_AVAILABLE:
        NODE_DISPLAY_NAME_MAPPINGS.update({
            "HX_QwenPromptPreset": "HX-BOX - 🖼️ 文生图提示词预设（CLIP）",
        })

    # ── 🎵 YuE2 音乐节点 显示名 ──
    if _YUE2_AVAILABLE:
        NODE_DISPLAY_NAME_MAPPINGS.update({
            "HX_YuE2StylePrompt": "HX-BOX - 🎵 YuE2 风格提示",
            "HX_YuE2Lyrics": "HX-BOX - 🎵 YuE2 歌词",
            "HX_YuE2ScoreWorkbench": "HX-BOX - 🎵 YuE2 乐谱工作台",
            "HX_YuE2CoverPrep": "HX-BOX - 🎵 YuE2 翻唱准备",
            "HX_YuE2Transcription": "HX-BOX - 🎵 YuE2 转谱导入",
        })

    # ── 🎵 ACE Music Flash 节点 显示名 ──
    if _ACE_AVAILABLE:
        NODE_DISPLAY_NAME_MAPPINGS.update({
            "HX_AceCaption": "HX-BOX - 🎵 ACE 风格描述",
            "HX_AceLyrics": "HX-BOX - 🎵 ACE 歌词",
            "HX_AcePlan": "HX-BOX - 🎵 ACE 计划",
            "HX_AceCheck": "HX-BOX - 🎵 ACE 预检",
            "HX_AceExample": "HX-BOX - 🎵 ACE 官方范例",
        })

    # ── 🎞️ MiniMax 分镜生成 显示名 ──
    if _SHOT_GEN_AVAILABLE:
        NODE_DISPLAY_NAME_MAPPINGS.update({
            "HX_ShotGen": "HX-🎞️ 分镜图生成",
            "HX_BatchImagesUnpack": "HX-📦 批量图片（解包）",
        })

    print_success("\n" + HX_LOGO)
    print_success("="*50)
    print_success("🚀 [HX-BOX] HX_ToolBox Core Modules Loaded Successfully!")
    print_success("="*50 + "\n")

except Exception as e:
    print_error("\n" + "="*50)
    print_error("🚨 [HX-BOX] FATAL ERROR: HX_ToolBox Loading Failed!")
    print_error(f"❌ Error Detail: {str(e)}")
    traceback.print_exc()  
    print_error("="*50 + "\n")

__all__ = ['NODE_CLASS_MAPPINGS', 'NODE_DISPLAY_NAME_MAPPINGS', 'WEB_DIRECTORY']