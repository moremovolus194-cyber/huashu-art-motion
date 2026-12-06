"""Shared validation for the clip-level camera option."""


def camera_errors(spec):
    """Return diagnostics for camera options that the renderer cannot honor."""
    if not isinstance(spec, dict):
        return []
    errors = []
    hint = 'camera 必须写在 spec.data.camera（smooth 或 snap）'
    if 'camera' in spec:
        errors.append(f'camera: {hint}')
    data = spec.get('data')
    if isinstance(data, dict) and data.get('camera') not in (None, 'smooth', 'snap'):
        errors.append(f'data.camera: {hint}')
    cues = spec.get('cues')
    if isinstance(cues, list):
        for i, cue in enumerate(cues):
            if not isinstance(cue, dict):
                continue
            if 'camera' in cue:
                errors.append(f'cues[{i}].camera: {hint}')
            cue_data = cue.get('data')
            if isinstance(cue_data, dict) and 'camera' in cue_data:
                errors.append(f'cues[{i}].data.camera: {hint}')
    return errors
