import torch


def compute_gradient_penalty(discriminator, real_samples, fake_samples, tag_samples=None):
    """计算WGAN-GP的梯度惩罚项"""
    batch_size = real_samples.size(0)
    device = real_samples.device
    # 随机插值
    alpha = torch.rand(batch_size, 1, 1, device=device)
    interpolates = (alpha * real_samples + (1 - alpha) * fake_samples).requires_grad_(True)
    
    critic_interpolates = discriminator(interpolates, tag_samples)
    
    # 计算梯度
    gradients = torch.autograd.grad(
        outputs=critic_interpolates,
        inputs=interpolates,
        grad_outputs=torch.ones_like(critic_interpolates, device=device),
        create_graph=True,
        retain_graph=True,
        only_inputs=True  # 仅对interpolates求导
    )[0]  # 取第一个输出（梯度）
    
    # 计算梯度范数惩罚
    gradients = gradients.reshape(batch_size, -1)  # 展平
    gradient_penalty = ((gradients.norm(2, dim=1) - 1) ** 2).mean()
    return gradient_penalty
