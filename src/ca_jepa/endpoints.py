"""Measurement descriptors from explicit masks; no automatic endpoint admission.

Physical distances require a documented pixel calibration. A proxy mask or
texture statistic never becomes a biological outcome without an annotation audit.
"""
import numpy as np
from scipy import ndimage


def whad_gap_mask(main_cell_mask, detached_cell_masks=()):
    """Convert WHAD's documented white-cell masks to a Boolean gap mask.

    Source: Iheme et al., DOI 10.1109/IEEEDATA.2024.3481394,
    Records and Storage / WHAD Records. Detached-cell annotations must be
    unioned with the main-cell annotation before taking the complement.
    This conversion supplies neither biological identity nor pixel calibration.
    """
    if main_cell_mask is None:
        raise ValueError('A main-cell mask is required; detached cells alone are incomplete')

    def cell_mask(value):
        array = np.asarray(value)
        if array.ndim != 2 or not array.size:
            raise ValueError('A nonempty 2D cell mask is required')
        allowed = [False, True] if array.dtype == bool else [0, 255]
        if not np.isfinite(array).all() or not np.isin(array, allowed).all():
            raise ValueError('WHAD cell masks must be Boolean or binary 0/255')
        return array.astype(bool)

    cells = cell_mask(main_cell_mask).copy()
    for detached in detached_cell_masks:
        additional = cell_mask(detached)
        if additional.shape != cells.shape:
            raise ValueError('WHAD cell-mask dimensions differ')
        cells |= additional
    return ~cells


def scratch_morphology(mask, image=None, *, pixel_size_um=None, edge_width=3):
    mask=np.asarray(mask)
    if not np.isfinite(mask).all() or not np.isin(mask,[0,1]).all():raise ValueError('Finite binary wound mask required')
    mask=mask.astype(bool)
    if mask.ndim!=2 or not mask.size:raise ValueError('Nonempty 2D wound mask required')
    if not isinstance(edge_width,int) or edge_width<1:raise ValueError('Positive integer edge width required')
    if pixel_size_um is not None and (not np.isfinite(pixel_size_um) or pixel_size_um<=0):raise ValueError('Invalid physical calibration')
    area=int(mask.sum());boundary=mask & ~ndimage.binary_erosion(mask)
    _,components=ndimage.label(mask)
    filled=ndimage.binary_fill_holes(mask);_,holes=ndimage.label(filled & ~mask)
    output={'gap_area_pixels':area,'gap_area_fraction':float(mask.mean()),'boundary_pixels':int(boundary.sum()),
            'components':int(components),'holes':int(holes),'euler_characteristic':int(components-holes),
            'area_um2':None if pixel_size_um is None else area*pixel_size_um**2}
    if image is not None:
        image=np.asarray(image,dtype=float)
        if image.shape!=mask.shape or not np.isfinite(image).all():raise ValueError('Image/mask mismatch')
        band=ndimage.binary_dilation(mask,iterations=edge_width) & ~mask
        values=image[band]
        output.update(edge_texture_mean=None if not values.size else float(values.mean()),
                      edge_texture_sd=None if not values.size else float(values.std()))
        # Texture is not cell density. That requires validated cell instances.
    return output


def closure_interval(times, areas, threshold=.05):
    times=np.asarray(times,dtype=float);areas=np.asarray(areas,dtype=float)
    if times.ndim!=1 or areas.shape!=times.shape or not len(times) or not np.isfinite(times).all() or not np.isfinite(areas).all():
        raise ValueError('Finite paired observations required')
    if not np.all(np.diff(times)>0) or np.any(areas<0) or areas[0]<=0 or not 0<threshold<1:
        raise ValueError('Invalid closure trajectory')
    crossings=np.flatnonzero(areas/areas[0]<=threshold)
    if not len(crossings):return {'status':'right_censored','lower':float(times[-1]),'upper':None}
    index=int(crossings[0])
    return {'status':'interval_censored','lower':float(times[max(0,index-1)]),'upper':float(times[index])}


def closure_rate(times, areas):
    times=np.asarray(times,dtype=float);areas=np.asarray(areas,dtype=float)
    if times.ndim!=1 or len(times)<2 or times.shape!=areas.shape or not np.isfinite(times).all() or not np.isfinite(areas).all() or np.any(areas<0) or not np.all(np.diff(times)>0):
        raise ValueError('At least two strictly ordered finite measurements required')
    return -np.diff(areas)/np.diff(times)
