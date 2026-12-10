-- =============================================================================
-- RealityCheck AI - Private Storage Bucket & Policies
-- =============================================================================

INSERT INTO storage.buckets (id, name, public)
VALUES ('media-uploads', 'media-uploads', false)
ON CONFLICT (id) DO NOTHING;

-- Users can only access files inside their own user_id folder: <user_id>/<filename>
CREATE POLICY "Users can upload to own folder"
ON storage.objects FOR INSERT
TO authenticated
WITH CHECK (
    bucket_id = 'media-uploads'
    AND (storage.foldername(name))[1] = auth.uid()::text
);

CREATE POLICY "Users can view own files"
ON storage.objects FOR SELECT
TO authenticated
USING (
    bucket_id = 'media-uploads'
    AND (storage.foldername(name))[1] = auth.uid()::text
);

CREATE POLICY "Users can delete own files"
ON storage.objects FOR DELETE
TO authenticated
USING (
    bucket_id = 'media-uploads'
    AND (storage.foldername(name))[1] = auth.uid()::text
);
