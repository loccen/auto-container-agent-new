"""
Scanner 模块单元测试
"""

import pytest
import tempfile
import shutil
from pathlib import Path
from autocontainer.core.scanner import ProjectScanner, scan_project, ProjectContext


class TestProjectScanner:
    """项目扫描器测试类"""
    
    @pytest.fixture
    def temp_project(self):
        """创建临时测试项目"""
        temp_dir = tempfile.mkdtemp()
        project_path = Path(temp_dir) / "test_project"
        project_path.mkdir()
        
        # 创建测试文件结构
        (project_path / "requirements.txt").write_text("flask==2.3.0\nredis==4.5.0")
        (project_path / "README.md").write_text("# Test Project")
        (project_path / "app.py").write_text("# Main application")
        
        # 创建应该被忽略的目录
        (project_path / "node_modules").mkdir()
        (project_path / "node_modules" / "package.json").write_text("{}")
        
        # 创建 .git 目录（应该被忽略）
        (project_path / ".git").mkdir()
        (project_path / ".git" / "config").write_text("[core]")
        
        yield project_path
        
        # 清理
        shutil.rmtree(temp_dir)
    
    def test_scanner_initialization(self, temp_project):
        """测试扫描器初始化"""
        scanner = ProjectScanner(str(temp_project))
        # 使用 resolve() 规范化路径以处理符号链接
        assert scanner.project_path.resolve() == temp_project.resolve()
        assert scanner.total_files == 0
        assert scanner.scanned_files == 0
    
    def test_scanner_invalid_path(self):
        """测试无效路径"""
        with pytest.raises(ValueError, match="项目路径不存在"):
            ProjectScanner("/nonexistent/path")
    
    def test_scan_detects_config_files(self, temp_project):
        """测试配置文件检测"""
        scanner = ProjectScanner(str(temp_project))
        context = scanner.scan()
        
        assert isinstance(context, ProjectContext)
        assert "requirements.txt" in context.detected_files
        assert "README.md" in context.detected_files
        assert len(context.file_contents) > 0
    
    def test_scan_ignores_directories(self, temp_project):
        """测试忽略目录"""
        scanner = ProjectScanner(str(temp_project))
        context = scanner.scan()
        
        # node_modules 中的文件不应该被扫描
        assert not any("node_modules" in f for f in context.detected_files)
        
        # .git 中的文件不应该被扫描
        assert not any(".git" in f for f in context.detected_files)
    
    def test_scan_reads_file_content(self, temp_project):
        """测试文件内容读取"""
        scanner = ProjectScanner(str(temp_project))
        context = scanner.scan()
        
        # 检查 requirements.txt 内容
        assert "requirements.txt" in context.file_contents
        assert "flask==2.3.0" in context.file_contents["requirements.txt"]
    
    def test_scan_project_convenience_function(self, temp_project):
        """测试便捷函数"""
        context = scan_project(str(temp_project))
        
        assert isinstance(context, ProjectContext)
        # 使用 resolve() 规范化路径以处理符号链接
        assert Path(context.project_path).resolve() == temp_project.resolve()
        assert context.total_files >= 3  # 至少有 3 个文件
    
    def test_context_to_dict(self, temp_project):
        """测试上下文转换为字典"""
        context = scan_project(str(temp_project))
        context_dict = context.to_dict()
        
        assert "project_path" in context_dict
        assert "detected_files" in context_dict
        assert "file_contents" in context_dict
        assert isinstance(context_dict["detected_files"], list)
    
    def test_context_to_json(self, temp_project):
        """测试上下文转换为 JSON"""
        context = scan_project(str(temp_project))
        json_str = context.to_json()
        
        assert isinstance(json_str, str)
        assert "project_path" in json_str
        assert "detected_files" in json_str
    
    def test_get_summary(self, temp_project):
        """测试获取扫描摘要"""
        scanner = ProjectScanner(str(temp_project))
        scanner.scan()
        summary = scanner.get_summary()
        
        assert "项目路径" in summary
        assert "总文件数" in summary
        assert str(temp_project) in summary


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
